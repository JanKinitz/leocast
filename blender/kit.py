"""Kürzel für neue Figuren: Bühne leeren, Materialien, Gesicht, Gliedmaßen, Mütze und Standard-Bewegungen."""
from figlib import *

T_I = 3.5
M = {}


def start(tap, idle=None, T=2.8, rollh=0.95):
    """Szene leeren, Materialien anlegen, Bewegungskurven und leere Figur zurückgeben"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base = {
        "squash": [(0.02, 2, 0)], "lean": [(0.055, 1, 0)], "yaw": [(0.16, 1, 0)], "nod": [(0.02, 2, 0.1)],
        "armL": [(0.11, 2, 0.1)], "armR": [(0.11, 2, 0.4)], "lid": [blink_at(0.95, 2.75, 3.0)],
        "lookx": [lambda t: 0.27 * (smooth(0.8, 1.0, t) - smooth(1.6, 1.8, t)) - 0.27 * (smooth(1.9, 2.1, t) - smooth(2.8, 3.0, t))],
    }
    base.update(idle or {})
    for k, pts in tap.items():
        for (a, _), (b, _) in zip(pts, pts[1:]):
            assert b > a, (k, a, b)
    C = Curves(base, tap, T_I, T)
    C.rollh = rollh
    M.update(
        haut=mat_basic("haut", rough=0.6, sss=0.2, sheen=0.4),
        vinyl=mat_basic("vinyl", rough=0.32, coat=0.45, sss=0.25),
        lack=mat_basic("lack", rough=0.22, coat=1.0),
        filz=mat_basic("filz", rough=0.85, sheen=0.8, bump=(28, 0.25, 0.02)),
        weich=mat_basic("weich", rough=0.55, sss=0.5, sss_scale=0.12, sheen=0.3),
        holz=mat_basic("holz", rough=0.8, bump=(20, 0.6, 0.03)),
        waffel=mat_basic("waffel", rough=0.7, sss=0.2, bump=(40, 0.25, 0.015)),
        eis=mat_basic("eis", rough=0.45, sss=0.6, sss_scale=0.1, coat=0.15, bump=(17, 0.35, 0.03)),
        gold=mat_basic("gold", rough=0.25, coat=0.6, emit=0.12, spec=0.9),
        leucht=mat_basic("leucht", rough=0.35, emit=1.1),
        auge=mat_basic("auge", rough=0.08, coat=1.0, spec=0.6),
        mund=mat_basic("mund", rough=0.35, coat=0.4),
        fell=mat_hair(), hell=mat_hair("hell", tip=1.25, root=0.85), sonnig=mat_hair("sonnig", tip=1.75, root=1.1))
    return C, Figure(C)


# ---------------------------------------------------------------- Bewegungs-Vorlagen
def FACE(c=0.22, l=0.87, a=1.15, b=2.3, T=2.8, n=5):
    """Gesicht: ducken bis c, staunen in der Luft, landen bei l, lachen von a bis b (n Lachsilben)"""
    st = (b - a) / n
    op = [(0, 0), (c - 0.02, 0.08), (c + 0.16, 1.0), (l - 0.07, 0.85), (l + 0.05, 0.3)]
    for i in range(n):
        op += [(a + i * st, 1.0), (a + (i + 0.55) * st, 0.65)]
    return {
        "open": op + [(b + 0.15, 0.05), (T - 0.05, 0), (T, 0)],
        "grin": [(0, 0), (c + 0.18, 0.2), (a + 0.05, 0.5), (b, 0.4), (T, 0)],
        "joy": [(0, 0), (a - 0.13, 0), (a + 0.05, 1), (b, 1), (b + 0.17, 0), (T, 0)],
        "lid": [(0, 0), (c * 0.55, 0.5), (c + 0.02, 0.45), (c + 0.1, 0), (l - 0.01, 0), (l + 0.05, 0.65), (l + 0.16, 0), (T, 0)],
        "wide": [(0, 0), (c + 0.02, 0), (c + 0.2, 1), (l - 0.07, 0.7), (l + 0.13, 0), (T, 0)],
        "lookz": [(0, 0), (c, 0.25), (c + 0.28, 0.1), (l + 0.13, 0), (T, 0)],
    }


def HOP(j=0.36, c=0.22, l=0.87, spin=1, T=2.8, sq=0.26):
    """Ducken, springen (mit Drehung), landen, nachfedern"""
    m = (c + l) / 2
    d = {
        "squash": [(0, 0), (c, -sq), (c + 0.12, 0.12), (m, 0.02), (l - 0.07, 0.04), (l + 0.03, -sq), (l + 0.19, 0.10), (l + 0.34, -0.05), (l + 0.49, 0.02), (l + 0.65, 0), (T, 0)],
        "jump": [(0, 0), (c + 0.02, 0), (c + 0.18, j * 0.7), (m + 0.02, j), (l - 0.15, j * 0.7), (l, 0), (T, 0)],
        "nod": [(0, 0), (c, 0.15), (c + 0.2, -0.1), (l + 0.04, 0.12), (l + 0.35, -0.05), (T - 0.5, -0.05), (T, 0)],
    }
    if spin:
        d["yaw"] = [(0, 0), (c, -0.35 * spin), (l, 6.5 * spin), (l + 0.16, 6.2 * spin), (l + 0.31, 6.283 * spin), (T, 6.283 * spin)]
    return d


def SWAY(a=1.2, n=5, st=0.23, amp=0.12, T=2.8):
    """Im Takt hin und her wiegen"""
    return [(0, 0), (a - 0.15, 0)] + [(a + st * (i + 0.5), amp * (-1) ** i) for i in range(n)] + [(a + st * (n + 0.9), 0), (T, 0)]


def ARMS(up=1.2, c=0.22, l=0.87, a=1.2, wave=None, n=5, st=0.23, T=2.8, low=0.35):
    """Arme: beim Ducken zurück, in der Luft hoch, danach wave = L, R oder beide winken"""
    def one(w):
        p = [(0, 0), (c - 0.02, -0.45), (c + 0.2, up), (l - 0.17, up * 0.85), (l + 0.03, 0.05)]
        for i in range(n):
            p += [(a + i * st, up if w else low), (a + (i + 0.5) * st, up * 0.6 if w else low * 0.5)]
        return p + [(a + n * st + 0.2, 0.05), (T, 0)]
    return {"armL": one(wave in ("L", "beide")), "armR": one(wave in ("R", "beide"))}


def phase(C, t, n):
    """Winkel, der in Schleife und Antipp-Film je n volle Runden dreht"""
    return 2 * math.pi * n * t / (C.T_idle if C.mode == "idle" else C.T_tap)


# ---------------------------------------------------------------- Teile
def ell(fig, name, c, s, mat, col, anim=None, nu=56, nv=36, R=None, lag=0.0):
    """Ellipsoid; col: Farbe oder Funktion der Punkte"""
    U, F = sphere(nu, nv)
    V = U * np.broadcast_to(np.asarray(s, float), (3,))
    if R is not None:
        V = V @ np.asarray(R).T
    V = V + np.asarray(c, float)
    return Part(fig, name, V, F, M[mat], col(V) if callable(col) else col, anim=anim, lag=lag)


def pill(fig, name, p0, p1, r0, r1, mat, col, anim=None, nu=28):
    V, F = capsule(p0, p1, r0, r1, 30, nu)
    return Part(fig, name, V, F, M[mat], col(V) if callable(col) else col, anim=anim)


def pipe(fig, name, path, r, mat, col, anim=None, nu=14, caps=True):
    V, F = tube(path, r, nu, caps)
    return Part(fig, name, V, F, M[mat], col(V) if callable(col) else col, anim=anim)


def lathe(zs, rs, nu=96, n=90, sy=1.0):
    """Drehkörper aus Höhen und Radien (weich verbunden)"""
    q = np.linspace(0, 1, len(zs))
    k = np.linspace(0, 1, n)
    z, r = PchipInterpolator(q, zs)(k), PchipInterpolator(q, rs)(k)
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
    V = np.stack([np.cos(a)[None] * r[:, None], np.sin(a)[None] * r[:, None] * sy, np.broadcast_to(z[:, None], (n, nu))], -1).reshape(-1, 3)
    return V, grid_faces(nu, n, True)


def ring(fig, name, c, rx, ry, r, mat, col, anim=None, nu=14):
    al = np.linspace(0, 2 * math.pi, 73)
    return pipe(fig, name, np.stack([c[0] + rx * np.cos(al), c[1] + ry * np.sin(al), c[2] + 0 * al], 1), r, mat, col, anim, nu, caps=False)


def flausch(fig, part, n, L, col=0xfffaf0, mat="hell", clump=0.3, nclump=400, comb=(0, 0, -0.1), swing=0.03, npt=4, radius=0.0038, mask=None):
    c = srgb(col) if isinstance(col, int) else col
    return Fur(fig, part, n, L if callable(L) else (lambda R: L + 0 * R[:, 0]), c if callable(c) else (lambda R: c + 0 * R), M[mat], comb=comb, clump=clump, nclump=nclump, swing=swing, npt=npt, radius=radius, mask=mask)


def arm_anim(name, pivot, side, reach=0.45):
    pivot = np.asarray(pivot, float)

    def an(P, tl, C, t):
        w = np.clip(np.linalg.norm(P - pivot, axis=1) / reach, 0, 1)
        return turn(P, pivot, "y", -side * C(name, tl - 0.05 * w), 0.75 + 0.25 * w)
    return an


def blush(V, c, pts, r=0.12, col=0xff7f95, amt=0.8):
    """Bäckchen auf die Vorderseite malen; pts = [(x, z)…]"""
    c = np.array(np.broadcast_to(c, V.shape), float)
    for x, z in pts:
        d = np.hypot(V[:, 0] - x, (V[:, 2] - z) * 1.2)
        k = (smooth(r, r * 0.2, d) * (V[:, 1] < 0) * amt)[:, None]
        c = c * (1 - k) + srgb(col) * k
    return c


class Gesicht:
    """Augen, Brauen und Mund auf einem Teil"""

    def __init__(self, fig, part, ex, ez, er, iris, lid, mz=None, mw=0.17, mh=0.17, off=0.01, teeth=0, brow=0x553322, bz=None, bw=None, yaw=0.12, curve=0.42, sink=0.33, lidmat="haut", lash=0x1b1020, open_=78, boff=0.02, cx=0.0):
        self.bvh = fig.bvh(part)
        for s in (-1, 1):
            Eye(fig, self.front(cx + s * ex, ez) + np.array([0, er * sink, 0]), er, iris, lid, s, M[lidmat], M["auge"], yaw=yaw, lash=lash, open_=open_)
            if brow is not None:
                w = bw or er * 0.5
                c = self.front(cx + s * ex * 1.06, bz or ez + er * 1.42, boff)
                q = np.linspace(-1, 1, 24)
                pipe(fig, "braue", np.stack([c[0] + q * w, c[1] + 0.02 * q ** 2, c[2] - 0.38 * w * q ** 2 - s * q * w * 0.2], 1), 0.3 * w * np.sqrt(1.02 - q ** 2) + 0.003, "haut", srgb(brow),
                     anim=lambda P, tl, C, t: P + np.array([0, 0, 0.045]) * (C("wide", tl) + 0.5 * C("joy", tl))[:, None], nu=12)
        self.mouth = Mouth(fig, self.bvh, cx, mz, mw, mh, M["mund"], off=off, curve=curve, teeth=teeth) if mz else None

    def front(self, x, z, off=0.0):
        h = self.bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
        return np.array([x, h[0].y - off, z])

    def mask(self, pad=0.04):
        return lambda R, t, C: 1 - 0.97 * self.mouth.inside(R[:, 0], R[:, 2], C, t, pad) * (R[:, 1] < 0)

    @staticmethod
    def frei(R, L, ex, ez, er, lo=0.1):
        """Fell rund um die Augen kürzen"""
        for s in (-1, 1):
            d = np.hypot(R[:, 0] - s * ex, (R[:, 2] - ez) / 1.12)
            L = np.where(R[:, 1] < 0, L * (lo + (1 - lo) * smooth(er * 0.9, er * 1.6, d)), L)
        return L


def zipfelmuetze(fig, z0, k=1.0, col=0xe02433, cx=0.02):
    """Rote Zipfelmütze mit Fellrand und Bommel; k = Größe"""
    q = np.linspace(0, 1, 70)
    path = np.stack([cx + k * 0.46 * smooth(0.25, 1.0, q) ** 1.1, 0 * q, z0 + k * (0.62 * np.sin(np.clip(q * 1.25, 0, 1.25) * math.pi / 2) - 0.30 * smooth(0.65, 1.0, q))], 1)

    def hat(P, tl, C, t):
        w = np.clip((P[:, 2] - z0 - 0.04 * k) / (0.5 * k) + np.clip(P[:, 0] - cx - 0.03, 0, 1) * 1.6, 0, 1.3)
        a = 3.0 * (C("lean", tl) - C("lean", tl - 0.16)) + 0.35 * (C("squash", tl - 0.05) - C("squash", tl - 0.20)) + 0.05 * np.sin(phase(C, t, 2)) * (C.mode == "idle")
        P = turn(P, np.array([cx, 0, z0 + 0.06 * k]), "y", -np.clip(a, -0.55, 0.55), np.minimum(w, 1))
        P = P + np.stack([0 * w, 0 * w, np.clip(0.9 * (C("jump", tl - 0.10) - C("jump", tl)), -0.07, 0.10) * w], 1)
        tl -= 0.02 * w
        return P
    r = k * (0.265 * (1 - q) ** 0.72 + 0.035) * (1 + 0.035 * np.sin(q * 30) * smooth(0.2, 0.5, q))
    pipe(fig, "muetze", path, r, "filz", srgb(col), hat, 40)
    rp = ring(fig, "rand", (cx, 0, z0 + 0.005), 0.265 * k, 0.25 * k, 0.062 * k, "filz", srgb(0xf4f1ea), hat)
    flausch(fig, rp, 9000, 0.07 * k, nclump=700)
    bp = ell(fig, "bommel", path[-1] + np.array([0.02, 0, -0.03]), 0.075 * k, "filz", srgb(0xf4f1ea), hat)
    flausch(fig, bp, 6000, 0.07 * k, nclump=350)
    return hat


def rohr_anim(fn):
    """Schlauch, dessen Pfad sich jedes Bild neu berechnet: fn(C, t) → Punkte"""
    return lambda P, tl, C, t: fn(C, t)


def los(fig, C, name, height=3.0, cam_z=1.25):
    stage(samples=int(os.environ.get("SPP", 12)), height=height, cam_z=cam_z)
    main(fig, C, os.environ.get("OUT", f"/home/claude/out/{name}"))
