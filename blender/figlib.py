"""Baukasten für die Leocast-Figuren in Blender (bpy, Cycles).

Idee: Alles liegt als Punktwolke in Ruhelage vor. Pro Bild werden erst die Einzelteile bewegt (Arme, Lider, Mund),
dann verformt eine gemeinsame Funktion die ganze Figur (stauchen, biegen, drehen, springen). Weiter außen liegende
Punkte (Haarspitzen, Mützenzipfel) lesen die Bewegung etwas später aus: So schwingt alles weich nach.
Achsen: x rechts, y nach hinten (Kamera schaut aus -y), z oben, Boden z = 0.
"""
import math, os, sys
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

rng = np.random.default_rng(7)
FPS = 24


def srgb(h):
    c = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def turn(P, pivot, axis, a, w=1.0):
    """Um einen Drehpunkt drehen, wahlweise mit Gewicht je Punkt (weiche Gelenke); a darf je Punkt verschieden sein"""
    a = np.broadcast_to(np.asarray(a, float) * w, (len(P),))
    q = P - pivot
    c, s = np.cos(a), np.sin(a)
    x, y, z = q.T
    if axis == "x":
        r = np.stack([x, y * c - z * s, y * s + z * c], 1)
    elif axis == "y":
        r = np.stack([x * c + z * s, y, -x * s + z * c], 1)
    else:
        r = np.stack([x * c - y * s, x * s + y * c, z], 1)
    return r + pivot


# ------------------------------------------------------------ Bewegungskurven
def beruhigen(tap):
    """Fürs Bettgehen (22.12.2026): kein Lachen mehr. In der letzten Freude-Phase („joy“) bleibt der Mund ein ruhiges,
    leicht offenes Lächeln, sonst öffnet er sich kleiner; das Wiegen am Ende fällt sanfter aus."""
    tap = dict(tap)
    if "open" not in tap or "joy" not in tap:
        return tap
    joy = tap["joy"]
    ende = max(i for i, (_, v) in enumerate(joy) if v >= 1)
    an = ende
    while an > 0 and joy[an - 1][1] >= 1:
        an -= 1
    a, b, T = joy[an][0] - 0.12, joy[ende][0], tap["open"][-1][0]
    vorher = [(t, 0.6 * v if v > 0.3 else v) for t, v in tap["open"] if t < a - 0.14]
    tap["open"] = vorher + [(a, 0.16), (a + 0.25, 0.20), (b - 0.05, 0.18), (b + 0.18, 0.0), (T, 0)]
    if "wide" in tap:
        tap["wide"] = [(t, 0.75 * v) for t, v in tap["wide"]]
    if "lean" in tap:
        tap["lean"] = [(t, 0.8 * v if t > a - 0.3 else v) for t, v in tap["lean"]]
    return tap


class Curves:
    """Kurven je Name. Ruhe: Summe von Sinus-Schwingungen (nahtlose Schleife). Tippen: weiche Kurve durch Stützpunkte."""

    def __init__(self, idle, tap, T_idle, T_tap):
        self.idle, self.T_idle, self.T_tap = idle, T_idle, T_tap
        self.tap = {}
        tap = beruhigen(tap)
        for k, pts in tap.items():
            t, v = zip(*pts)
            self.tap[k] = PchipInterpolator(t, v)
        self.mode = "idle"

    def _idle(self, name, t):
        r = np.zeros_like(np.asarray(t, float))
        for spec in self.idle.get(name, ()):
            if callable(spec):
                r = r + spec(np.mod(t, self.T_idle))
            else:
                amp, n, ph = spec
                r = r + amp * np.sin(2 * np.pi * (n * t / self.T_idle + ph))
        return r

    def __call__(self, name, t):
        t = np.asarray(t, float)
        if self.mode == "idle":
            return self._idle(name, t)
        r = self._idle(name, np.zeros_like(t))
        if name in self.tap:
            r = r + self.tap[name](np.clip(t, 0, self.T_tap))
        return r


def blink_at(*times, width=0.2):
    def f(t):
        r = 0
        for t0 in times:
            r = np.maximum(r, np.clip(1 - np.abs((t - t0) / (width / 2)), 0, 1) ** 0.6)
        return r
    return f


def deform(P, tl, C):
    """Ganze Figur: stauchen → biegen → drehen → springen. tl = Zeit je Punkt (Nachschwingen)"""
    z = np.maximum(P[:, 2], 0)
    fast = tl - 0.008 * z      # Höhe fast ohne Verzug, sonst klappen Mützen zusammen
    tl = tl - 0.035 * z
    sq = C("squash", fast)
    sz = 1 + sq
    sxy = 1 / np.sqrt(np.maximum(sz, 0.3))
    # unten mehr in die Breite als oben: wirkt schwerer
    belly = 1 + (sxy - 1) * (1.25 - 0.3 * np.clip(z, 0, 2))
    x, y, zz = P[:, 0] * belly, P[:, 1] * belly, P[:, 2] * sz
    a = C("lean", tl) * np.clip(zz, 0, 3) * 0.8
    c, s = np.cos(a), np.sin(a)
    x, zz = x * c + zz * s * 0.6, zz * (0.5 + 0.5 * c) - x * s
    n = C("nod", tl) * np.clip(zz, 0, 3) * 0.6
    y = y - zz * np.sin(n) * 0.6
    yaw = C("yaw", tl)
    c, s = np.cos(yaw), np.sin(yaw)
    x, y = x * c - y * s, x * s + y * c
    r = C("roll", tl)
    c, s = np.cos(r), np.sin(r)
    h = getattr(C, "rollh", 0.95)      # Höhe der Drehachse beim Rollen
    x, zz = x * c + (zz - h) * s, -x * s + (zz - h) * c + h
    return np.stack([x + C("dx", tl), y, zz + C("jump", fast)], 1)


# ------------------------------------------------------------ Material
def material(name, build):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(build(nt), out.inputs["Surface"])
    return m


def _set(node, **kw):
    for k, v in kw.items():
        node.inputs[k.replace("_", " ")].default_value = v


def attr(nt, name):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = name
    return a


def mat_basic(name, rough=0.45, coat=0.0, sss=0.0, sheen=0.0, bump=None, emit=0.0, sss_scale=0.08, spec=0.5):
    """Principled mit Farbe aus dem Punkt-Attribut „col“ """
    def b(nt):
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        c = attr(nt, "col")
        nt.links.new(c.outputs["Color"], p.inputs["Base Color"])
        _set(p, Roughness=rough, Coat_Weight=coat, Coat_Roughness=0.08, Subsurface_Weight=sss, Subsurface_Scale=sss_scale, Sheen_Weight=sheen, Sheen_Roughness=0.4)
        p.inputs["Specular IOR Level"].default_value = spec
        p.inputs["Subsurface Radius"].default_value = (1, 0.7, 0.5)
        if emit:
            nt.links.new(c.outputs["Color"], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = emit
        if bump:
            scale, strength, dist = bump
            r = attr(nt, "rest")
            n = nt.nodes.new("ShaderNodeTexNoise")
            _set(n, Scale=scale, Detail=5.0, Roughness=0.6)
            nt.links.new(r.outputs["Vector"], n.inputs["Vector"])
            bp = nt.nodes.new("ShaderNodeBump")
            _set(bp, Strength=strength, Distance=dist)
            nt.links.new(n.outputs[0], bp.inputs["Height"])
            nt.links.new(bp.outputs[0], p.inputs["Normal"])
        return p.outputs[0]
    return material(name, b)


def mat_hair(name="fell", tip=1.5, root=0.55, rough=0.45):
    """Fell: an der Wurzel dunkler, an den Spitzen heller und durchscheinend (leuchtet im Gegenlicht)"""
    def b(nt):
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        c = attr(nt, "col")
        info = nt.nodes.new("ShaderNodeHairInfo")
        mp = nt.nodes.new("ShaderNodeMapRange")
        for i, v in ((1, 0), (2, 1), (3, root), (4, tip)):
            mp.inputs[i].default_value = v
        nt.links.new(info.outputs["Intercept"], mp.inputs[0])
        mul = nt.nodes.new("ShaderNodeVectorMath")
        mul.operation = "SCALE"
        nt.links.new(c.outputs["Color"], mul.inputs[0])
        nt.links.new(mp.outputs[0], mul.inputs["Scale"])
        nt.links.new(mul.outputs[0], p.inputs["Base Color"])
        _set(p, Roughness=rough, Sheen_Weight=0.35, Sheen_Roughness=0.35)
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(mul.outputs[0], tr.inputs["Color"])
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = 0.3
        nt.links.new(p.outputs[0], mix.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[2])
        return mix.outputs[0]
    return material(name, b)


# ------------------------------------------------------------ Teile
class Part:
    """Netz mit eigener Bewegung: anim(P, tl, C, t) -> P (vor der Gesamtverformung)"""

    def __init__(self, fig, name, V, F, mat, col, anim=None, lag=0.0, free=False):
        self.V = np.asarray(V, float)
        self.F = F
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.V.tolist(), [], F)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(mat)
        a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", self.V.astype(np.float32).ravel())
        me.attributes.new("col", "FLOAT_COLOR", "POINT")
        self.me, self.anim, self.lag, self.free, self.parent = me, anim, lag, free, fig.parent
        self.set_col(col)
        self.ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.ob)
        fig.parts.append(self)

    def set_col(self, col):
        col = np.broadcast_to(np.asarray(col, float), (len(self.V), 3))
        a = np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32)
        self.me.attributes["col"].data.foreach_set("color", a.ravel())

    def put(self, P):
        self.me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.me.update()

    def pose(self, t, C):
        tl = np.full(len(self.V), t) - self.lag
        P = self.anim(self.V, tl, C, t) if self.anim else self.V
        if self.parent:
            P = self.parent(P, tl, C, t)
        self.put(P if self.free else deform(P, tl, C))


class Fur:
    """Fell auf einem Teil. length/col: Funktion der Wurzelpunkte. Haare bewegen sich mit dem Teil und schwingen nach."""

    def __init__(self, fig, part, n, length, col, mat, comb=(0, 0, -0.5), clump=0.6, nclump=700, radius=0.0035, swing=0.05, npt=6, mask=None, stand=1.0, frizz=0.12):
        V, F = part.V, part.F
        tri = np.array([t for f in F for t in ([(f[0], f[1], f[2])] + ([(f[0], f[2], f[3])] if len(f) == 4 else []))])
        a, b, c = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
        cr = np.cross(b - a, c - a)
        area = np.linalg.norm(cr, axis=1)
        idx = rng.choice(len(tri), n, p=area / area.sum())
        u, v = rng.random((2, n))
        flip = u + v > 1
        u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
        R = a[idx] + u[:, None] * (b - a)[idx] + v[:, None] * (c - a)[idx]
        N = cr[idx] / np.maximum(area[idx], 1e-9)[:, None]
        # Normalen glätten
        tree = cKDTree(R)
        _, nb = tree.query(R, 12)
        N = N[nb].mean(1)
        N /= np.linalg.norm(N, axis=1)[:, None]
        L = length(R) * (0.75 + 0.45 * rng.random(n))
        keep = L > 0.004
        R, N, L = R[keep], N[keep], L[keep]
        n = len(R)
        d = N * stand + np.asarray(comb(R) if callable(comb) else comb) + rng.normal(0, frizz, (n, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        s = np.linspace(0, 1, npt)
        bend = np.asarray(comb(R) if callable(comb) else comb) * np.ones((n, 3))
        S = R[:, None] + L[:, None, None] * (s[None, :, None] * d[:, None] + 0.45 * (s ** 2)[None, :, None] * bend[:, None])
        # Büschel: Spitzen ziehen sich zu Nachbarn
        if clump:
            ci = rng.choice(n, min(nclump, n), replace=False)
            _, near = cKDTree(R[ci]).query(R)
            G = S[ci[near]]
            w = clump * (s ** 1.5) * (0.6 + 0.4 * rng.random((n, 1)))
            S = S * (1 - w[..., None]) + G * w[..., None]
        self.S, self.s, self.n, self.npt = S, s, n, npt
        self.R = R
        self.part, self.swing, self.mask = part, swing, mask
        hc = bpy.data.hair_curves.new("fell")
        hc.add_curves([npt] * n)
        hc.materials.append(mat)
        ra = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
        rad = radius * (1 - 0.75 * s ** 2)
        ra.data.foreach_set("value", np.tile(rad, n).astype(np.float32))
        ca = hc.attributes.new("col", "FLOAT_COLOR", "CURVE")
        cc = np.clip(col(R) * (0.82 + 0.36 * rng.random((n, 1))), 0, 1)
        ca.data.foreach_set("color", np.concatenate([cc, np.ones((n, 1))], 1).astype(np.float32).ravel())
        self.hc = hc
        self.ob = bpy.data.objects.new("fell", hc)
        bpy.context.scene.collection.objects.link(self.ob)
        fig.furs.append(self)

    def pose(self, t, C):
        S = self.S
        if self.mask:
            m = self.mask(self.R, t, C)
            S = S[:, :1] + (S - S[:, :1]) * m[:, None, None]
        P = S.reshape(-1, 3)

        def where(tl):
            q = P
            if self.part.anim:
                q = self.part.anim(q, tl, C, t)
            if self.part.parent:
                q = self.part.parent(q, tl, C, t)
            return deform(q, tl, C)
        # Haar ohne und mit Verzug; der Ausschlag bleibt kleiner als ein Teil der Haarlänge (sonst weht Fell übers Auge)
        now = where(np.full(len(P), t) - self.part.lag)
        d = where(np.tile(t - self.swing * self.s ** 1.6, self.n) - self.part.lag) - now
        lim = 0.55 * np.linalg.norm(S - S[:, :1], axis=2).ravel() + 1e-9
        k = np.linalg.norm(d, axis=1)
        P = now + d * (lim / (lim + k))[:, None]
        self.hc.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel())
        self.ob.update_tag()
        self.hc.update_tag()


# ------------------------------------------------------------ Formen
def grid_faces(nu, nv, wrap_u=False):
    f = []
    for j in range(nv - 1):
        for i in range(nu if wrap_u else nu - 1):
            k = (i + 1) % nu
            f.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    return f


def sphere(nu=64, nv=40):
    """Kugel; Pole oben/unten, Außenseite zeigt nach außen"""
    th = np.linspace(0.001, math.pi - 0.001, nv)[::-1]
    ph = np.linspace(0, 2 * math.pi, nu, endpoint=False)
    T, Ph = np.meshgrid(th, ph, indexing="ij")
    V = np.stack([np.sin(T) * np.cos(Ph), np.sin(T) * np.sin(Ph), np.cos(T)], -1).reshape(-1, 3)
    return V, grid_faces(nu, nv, True)


def tube(path, radius, nu=16, caps=True):
    """Schlauch entlang eines Pfades; radius je Pfadpunkt"""
    path = np.asarray(path, float)
    n = len(path)
    radius = np.broadcast_to(radius, (n,)).astype(float).copy()
    T = np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    up = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
    V = []
    A = np.cross(T[0], up)
    for i in range(n):
        A = A - T[i] * (A @ T[i])
        A /= np.linalg.norm(A)
        B = np.cross(T[i], A)
        a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
        V.append(path[i] + radius[i] * (np.cos(a)[:, None] * A + np.sin(a)[:, None] * B))
    F = grid_faces(nu, n, True)
    V = np.concatenate(V)
    if caps:
        F = F + [tuple(range(nu))[::-1], tuple(range((n - 1) * nu, n * nu))]
    return V, F


def capsule(p0, p1, r0, r1, n=26, nu=28):
    """Weicher Stumpf von p0 nach p1 mit runden Enden"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    d = (p1 - p0) / L
    pts, rad = [], []
    for a in np.linspace(-math.pi / 2 + 0.02, 0, n // 3):
        pts.append(p0 + d * r0 * math.sin(a)); rad.append(r0 * math.cos(a))
    for s in np.linspace(0, 1, n // 3 + 2)[1:-1]:
        pts.append(p0 + d * L * s); rad.append(r0 + (r1 - r0) * s)
    for a in np.linspace(0, math.pi / 2 - 0.02, n // 3):
        pts.append(p1 + d * r1 * math.sin(a)); rad.append(r1 * math.cos(a))
    return tube(pts, np.array(rad), nu)


# ------------------------------------------------------------ Gesicht
class Eye:
    """Kullerauge: Farbe je Punkt aus dem Winkel zur Blickrichtung, dazu Ober- und Unterlid mit Wimpernkante.
    Kurven: lid (0 offen … 1 zu), joy (0 … 1 lachendes Auge), lookx, lookz, wide (Augen aufreißen)"""

    def __init__(self, fig, c, r, iris, lid_col, side, lid_mat, eye_mat, scale=(1, 0.68, 1.12), yaw=0.18, open_=78, iris_size=0.80, lash=0x1b1020, base_lid=0.0):
        self.c, self.r, self.side = np.asarray(c, float), r, side
        self.scale = np.array(scale)
        self.R = rot("z", side * yaw)
        self.iris, self.open, self.isz, self.base_lid = srgb(iris), open_, iris_size, base_lid
        self.U, F = sphere(128, 90)
        self.ball = Part(fig, "auge", self.U, F, eye_mat, (1, 1, 1), anim=self._ball)
        self.na, self.ns = 40, 14
        zero = np.zeros((self.na * self.ns, 3))
        G = grid_faces(self.na, self.ns)
        self.up = Part(fig, "lid", zero, G, lid_mat, srgb(lid_col), anim=lambda P, tl, C, t: self._lid(C, t, 1))
        self.lo = Part(fig, "lid", zero, G, lid_mat, srgb(lid_col), anim=lambda P, tl, C, t: self._lid(C, t, -1))
        self.nl = 10
        LV, LF = tube(np.stack([np.linspace(0, 1, self.na)] + [np.zeros(self.na)] * 2, 1), 0.1, self.nl)
        self.lash = Part(fig, "wimper", LV, LF, lid_mat, srgb(lash), anim=lambda P, tl, C, t: self._lash(C, t))

    def _place(self, U, C, t):
        w = 1 + 0.12 * float(C("wide", t))
        return (U * self.scale * self.r * w) @ self.R.T + self.c

    def _ball(self, P, tl, C, t):
        U = self.U
        g = np.array([float(C("lookx", t)) - self.side * 0.10, -1, float(C("lookz", t))])
        g = self.R.T @ g
        g /= np.linalg.norm(g)
        ang = np.degrees(np.arccos(np.clip(U @ g, -1, 1))) / (62 * self.isz)
        wide = float(C("wide", t))
        pup = 0.60 + 0.12 * wide
        up = np.array([0, 0, 1.0]) - g * g[2]
        up /= np.linalg.norm(up)
        v = U @ up  # oben/unten in der Iris
        col = np.ones((len(U), 3)) * np.array([0.93, 0.94, 0.97])
        iris = self.iris[None] * (0.55 + 1.1 * np.clip(0.35 - v * 1.3, 0, 1.3))[:, None]
        k = smooth(1.0, 0.95, ang)[:, None]
        col = col * (1 - k) + iris * k
        k = (smooth(1.02, 0.97, ang) * smooth(0.80, 0.93, ang))[:, None]
        col = col * (1 - k) + self.iris * 0.12 * k
        k = smooth(pup + 0.04, pup - 0.04, ang)[:, None]
        col = col * (1 - k) + np.array([0.006, 0.005, 0.012]) * k
        # Glanzpunkte: bleiben im Raum stehen (rechts oben groß, links unten klein)
        W = U @ self.R.T
        for d, size, st in (((0.34, -1, 0.46), 15, 1.0), ((-0.36, -1, -0.34), 7.5, 0.8)):
            d = np.array(d) / np.linalg.norm(d)
            a = np.degrees(np.arccos(np.clip(W @ d, -1, 1)))
            k = (smooth(size + 2, size - 2, a) * st)[:, None]
            col = col * (1 - k) + 6.0 * k
        self.ball.set_col(col)
        return self._place(U, C, t)

    def _edges(self, C, t, al):
        lid = np.clip(float(C("lid", t)) + self.base_lid, 0, 1)
        joy = np.clip(float(C("joy", t)), 0, 1)
        s = np.sin(al)
        up = (self.open + 14 * float(C("wide", t))) * (1 - lid) - 14 * lid
        lo = -80.0 + 66 * lid
        # lachen: unteres Lid schiebt hoch, Kante wird zum Bogen
        up = up * (1 - joy) + (38 * s - 10) * joy
        lo = lo * (1 - joy) + (38 * s - 10) * joy
        up = np.maximum(up, lo)
        return up, lo

    def _lid(self, C, t, which):
        al = np.linspace(0.0, math.pi, self.na)
        up, lo = self._edges(C, t, al)
        s = np.linspace(0, 1, self.ns)[:, None]
        phi = up + (178 - up) * s if which > 0 else lo + (-178 - lo) * s
        phi = np.radians(phi)
        rr = 1.075 - 0.02 * (which < 0)
        x = np.broadcast_to(np.cos(al), phi.shape)
        q = np.sin(al)
        U = np.stack([x, -q * np.cos(phi), q * np.sin(phi)], -1).reshape(-1, 3) * rr
        return self._place(U, C, t)

    def _lash(self, C, t):
        al = np.linspace(0.12, math.pi - 0.12, self.na)
        up, _ = self._edges(C, t, al)
        phi = np.radians(up)
        q = np.sin(al)
        path = np.stack([np.cos(al), -q * np.cos(phi), q * np.sin(phi)], 1) * 1.09
        V, _ = tube(path, 0.055 * np.sin(np.linspace(0.12, math.pi - 0.12, self.na)) ** 0.6 + 0.01, self.nl)
        return self._place(V, C, t)


class Mouth:
    """Mund auf der Körperoberfläche. Kurven: open (0 … 1), grin (Breite), mouthx. Zähne/Zunge als Farbe je Punkt."""

    def __init__(self, fig, bvh, x, z, w, h, mat, off=0.02, curve=0.42, teeth=0, base_open=0.0, line=0.035):
        self.bvh, self.x, self.z, self.w, self.h = bvh, x, z, w, h
        self.off, self.curve, self.teeth, self.base, self.line = off, curve, teeth, base_open, line
        self.nu, self.nv = 90, 50
        self.p = Part(fig, "mund", np.zeros((self.nu * self.nv, 3)), grid_faces(self.nu, self.nv), mat, (0, 0, 0), anim=self._anim)

    def shape(self, C, t):
        o = max(0, self.base + float(C("open", t)))
        w = self.w * (1 + 0.35 * float(C("grin", t))) * (1 - 0.12 * min(o, 1))
        return o, w

    def edges(self, C, t, u):
        """obere und untere Kante bei u = -1 … 1"""
        o, w = self.shape(C, t)
        top = self.curve * w * (u ** 2) * (1 - 0.35 * min(o, 1))
        round_ = np.sqrt(np.clip(1 - u ** 2, 0, 1)) ** 0.85
        bot = top - (self.line * w / 0.2 * (0.35 + 0.65 * round_) + self.h * o * round_) * np.clip(round_ * 4, 0, 1)
        return top, bot, o, w

    def inside(self, X, Z, C, t, pad):
        o, w = self.shape(C, t)
        u = (X - self.x) / (w + pad)
        top, bot, *_ = self.edges(C, t, np.clip(u, -1, 1))
        zz = Z - self.z
        d = np.maximum(np.maximum(zz - top - pad, bot - pad - zz), (np.abs(u) - 1) * w)
        return smooth(pad * 0.6, -pad * 0.5, d)

    def _anim(self, P, tl, C, t):
        u = np.linspace(-1, 1, self.nu)
        u = np.sin(u * math.pi / 2)
        top, bot, o, w = self.edges(C, t, u)
        v = np.linspace(0, 1, self.nv)[:, None]
        X = np.broadcast_to(self.x + u * w, (self.nv, self.nu))
        Z = self.z + bot + (top - bot) * v
        U = np.broadcast_to(u, Z.shape)
        Y = np.zeros_like(X)
        XF, ZF = X.ravel(), Z.ravel()
        Yf = np.empty(len(XF))
        for i in range(len(XF)):
            hit = self.bvh.ray_cast(Vector((XF[i], -5, ZF[i])), Vector((0, 1, 0)))
            Yf[i] = hit[0].y if hit[0] else 0.0
        Y = Yf.reshape(X.shape) - self.off
        # Farbe: dunkler Mund, Zunge unten, Zähne oben
        H = self.h * o + 1e-6
        dz = (top + self.z - Z)
        col = np.ones(X.shape + (3,)) * srgb(0x5a1030)
        col = col * (0.35 + 0.65 * smooth(0.0, 0.6, 1 - v))[..., None]
        k = smooth(1.05, 0.9, np.hypot(U / 0.62, (Z - self.z + H * 0.98) / (H * 0.52 + 1e-6))) * smooth(0.12, 0.3, o)
        tong = srgb(0xff6f91) * (0.75 + 0.35 * smooth(0.0, 0.6, 1 - np.abs(U)))[..., None]
        col = col * (1 - k[..., None]) + tong * k[..., None]
        if self.teeth:
            tw = 0.27
            k = np.zeros_like(X)
            for c in (-tw * 0.53, tw * 0.53):
                qx = np.abs((U - c) / (tw * 0.47))
                qz = dz / 0.085
                k = np.maximum(k, smooth(1.04, 0.94, (qx ** 4 + np.clip(qz, 0, 9) ** 4) ** 0.25))
            k = k * smooth(0.05, 0.2, o)
            col = col * (1 - k[..., None]) + np.array([0.95, 0.93, 0.88]) * k[..., None]
        self.p.set_col(col.reshape(-1, 3))
        return np.stack([XF, Y.ravel(), ZF], 1)


# ------------------------------------------------------------ Figur, Bühne, Rendern
class Figure:
    def __init__(self, C, fx=None):
        self.C, self.parts, self.furs, self.fx, self.parent = C, [], [], fx, None

    def bvh(self, part):
        return BVHTree.FromPolygons(part.V.tolist(), part.F)

    def pose(self, t):
        for p in self.parts:
            p.pose(t, self.C)
        for f in self.furs:
            f.pose(t, self.C)
        if self.fx:
            self.fx(t, self.C)


class Bits:
    """Kleine fliegende Teile (Sternchen, Flocken, Herzen) – eine Form, viele Kopien in einem Netz"""

    def __init__(self, fig, V, F, n, mat, cols):
        self.V0, self.n = np.asarray(V, float), n
        F2 = [tuple(i + k * len(V) for i in f) for k in range(n) for f in F]
        col = np.repeat(np.array([cols[i % len(cols)] for i in range(n)]), len(V), 0)
        self.p = Part(fig, "teilchen", np.tile(self.V0, (n, 1)), F2, mat, col, free=True)
        self.p.pose = lambda t, C: None

    def set(self, pos, size, spin, tilt=None):
        P = []
        for i in range(self.n):
            v = self.V0 @ rot("y", spin[i]).T
            if tilt is not None:
                v = v @ rot("z", tilt[i]).T
            P.append(v * size[i] + pos[i])
        self.p.put(np.concatenate(P))


def star_shape(n=5, inner=0.5, depth=0.35, bulge=True):
    V = [(0, -depth, 0), (0, depth, 0)]
    for i in range(2 * n):
        a = math.pi * i / n + math.pi / 2
        r = 1 if i % 2 == 0 else inner
        V.append((math.cos(a) * r, 0, math.sin(a) * r))
    F = []
    for i in range(2 * n):
        a, b = 2 + i, 2 + (i + 1) % (2 * n)
        F += [(0, a, b), (1, b, a)]
    return np.array(V, float), F


def stage(res=int(os.environ.get("RES", 400)), samples=12, cam_z=1.2, height=2.9, key=1.0):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.denoising_prefilter = "FAST"
    s.cycles.denoising_quality = "BALANCED"
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 2
    s.cycles.transparent_max_bounces = 4
    s.cycles.sample_clamp_indirect = 4
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = res
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.compression = 15
    s.view_settings.view_transform = "Khronos PBR Neutral"
    w = s.world or bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.62, 0.70, 1.0, 1)
    bg.inputs[1].default_value = 0.45

    def area(loc, size, power, color, target=(0, 0, 1.0)):
        l = bpy.data.lights.new("l", "AREA")
        l.size, l.energy, l.color = size, power * key, color
        o = bpy.data.objects.new("l", l)
        o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)
    area((2.2, -4.2, 4.6), 2.2, 330, (1, 0.93, 0.84))
    area((-4.2, -2.6, 1.6), 3.0, 85, (0.72, 0.82, 1))
    area((-2.6, 3.2, 3.6), 1.6, 520, (1, 0.78, 0.58))
    area((3.2, 2.6, 2.4), 1.6, 380, (0.62, 0.72, 1))
    cam = bpy.data.cameras.new("c")
    cam.lens_unit = "FOV"
    dist = 9.0
    cam.angle = 2 * math.atan(height / 2 / dist)
    co = bpy.data.objects.new("c", cam)
    co.location = (0, -dist, cam_z + 1.1)
    co.rotation_euler = (Vector((0, 0, cam_z)) - co.location).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(co)
    s.camera = co
    me = bpy.data.meshes.new("boden")
    me.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("boden", me)
    s.collection.objects.link(fl)
    fl.is_shadow_catcher = True


def knit(U01, V01, ncol, nrow, h=0.012):
    """Strickmuster: V-förmige Maschen als Höhe über (u, v) in 0 … 1"""
    c = (U01 * ncol) % 1.0
    side = np.abs(c - 0.5) * 2
    r = (V01 * nrow + side * 0.55) % 1.0
    return h * (np.sqrt(np.clip(np.sin(np.pi * r), 0, 1)) * np.sqrt(np.clip(np.sin(np.pi * ((c * 2) % 1.0)), 0, 1)))


def main(fig, C, out, prepare=None):
    """Aufruf: python <figur>.py still idle 0.5 tap 1.2 …   oder   python <figur>.py film idle|tap"""
    import time
    s = bpy.context.scene
    args = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    if args[0] == "still":
        for i in range(1, len(args), 2):
            C.mode, t = args[i], float(args[i + 1])
            fig.pose(t)
            s.render.filepath = f"{out}/still_{args[i]}_{t:.2f}.png"
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print("ZEIT", args[i], t, round(time.time() - t0, 1), flush=True)
    else:
        for mode in args[1:]:
            C.mode = mode
            T = C.T_idle if mode == "idle" else C.T_tap
            n = round(T * FPS)
            for i in range(n):
                p = f"{out}/{mode}_{i:04d}.png"
                if os.path.exists(p):
                    continue
                fig.pose(i / FPS)
                s.render.filepath = p
                bpy.ops.render.render(write_still=True)
            print("FERTIG", mode, n, flush=True)
