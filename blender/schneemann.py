"""Flocke: Schneemann mit Strickmütze, Schal und Fäustlingen.
Tippen: bibbert vor Kälte, der Kopf hüpft hoch und dreht sich einmal, landet, dann lacht und winkt er im Schneegestöber."""
from figlib import *

bpy.ops.wm.read_factory_settings(use_empty=True)
T_I, T_T = 3.5, 2.9
shiver = lambda a: [(0.10 + 0.045 * i, a * (-1) ** i) for i in range(14)]
C = Curves(
    idle={
        "squash": [(0.018, 2, 0)], "lean": [(0.045, 1, 0)], "yaw": [(0.14, 1, 0)],
        "htilt": [(0.09, 1, 0.08)], "armL": [(0.12, 2, 0)], "armR": [(0.12, 2, 0.35)], "lid": [blink_at(1.0, 2.7, 2.94)],
        "lookx": [lambda t: 0.28 * (smooth(0.9, 1.1, t) - smooth(1.6, 1.8, t)) - 0.28 * (smooth(1.9, 2.1, t) - smooth(2.7, 2.9, t))],
    },
    tap={
        "squash": [(0, 0), (0.08, -0.07), (0.70, -0.09), (0.82, -0.20), (0.94, 0.10), (1.12, 0.02), (1.40, 0), (1.52, -0.17), (1.68, 0.06), (1.82, -0.03), (2.0, 0.02), (2.2, 0), (2.9, 0)],
        "dx": [(0, 0)] + shiver(0.022) + [(0.76, 0), (2.9, 0)],
        "htilt": [(0, 0)] + shiver(0.05) + [(0.80, 0), (1.55, 0), (1.80, 0.14), (2.05, -0.10), (2.30, 0.12), (2.55, 0.0), (2.9, 0)],
        "hlift": [(0, 0), (0.08, -0.03), (0.80, -0.06), (0.98, 0.19), (1.14, 0.27), (1.30, 0.19), (1.48, 0), (1.54, -0.05), (1.64, 0.02), (1.75, 0), (2.9, 0)],
        "hspin": [(0, 0), (0.84, 0), (1.48, 6.283), (2.9, 6.283)],
        "lean": [(0, 0), (1.5, 0), (1.80, -0.08), (2.05, 0.07), (2.30, -0.07), (2.6, 0), (2.9, 0)],
        "armL": [(0, 0), (0.10, -0.65), (0.74, -0.70), (0.94, 1.0), (1.3, 0.9), (1.52, 0.1), (1.8, 0.45), (2.4, 0.4), (2.9, 0)],
        "armR": [(0, 0), (0.10, -0.65), (0.74, -0.70), (0.94, 1.0), (1.3, 0.9), (1.52, 0.1), (1.72, 1.15), (1.88, 0.65), (2.04, 1.2), (2.20, 0.65), (2.36, 1.15), (2.62, 0.2), (2.9, 0)],
        "open": [(0, 0), (0.10, 0.22), (0.72, 0.22), (0.90, 1.0), (1.35, 0.9), (1.5, 0.3), (1.7, 0.95), (1.85, 0.7), (2.0, 0.95), (2.15, 0.7), (2.3, 0.95), (2.65, 0.05), (2.9, 0)],
        "grin": [(0, 0), (0.12, -0.5), (0.72, -0.5), (0.9, -0.35), (1.4, -0.2), (1.7, 0.5), (2.35, 0.4), (2.9, 0)],
        "joy": [(0, 0), (1.55, 0), (1.72, 1), (2.40, 1), (2.56, 0), (2.9, 0)],
        "lid": [(0, 0), (0.12, 0.45), (0.72, 0.5), (0.86, 0), (1.46, 0), (1.52, 0.7), (1.62, 0), (2.9, 0)],
        "wide": [(0, 0), (0.80, 0), (0.94, 1.2), (1.40, 1.0), (1.55, 0), (2.9, 0)],
        "lookx": [(0, 0), (2.9, 0)],
        "snow": [(0, 0), (0.9, 0), (1.05, 1), (2.45, 1), (2.8, 0), (2.9, 0)],
    },
    T_idle=T_I, T_tap=T_T)
fig = Figure(C)
SNOW, BLUE, RED, WHITE, PINK, TEAL = srgb(0xf2f7ff), srgb(0xb8d4ff), srgb(0xe0263a), srgb(0xfff6ea), srgb(0xff9db5), srgb(0x17a8c4)
schnee = mat_basic("schnee", rough=0.75, sss=0.6, sss_scale=0.12, sheen=0.25, bump=(13, 0.35, 0.03))
wolle = mat_basic("wolle", rough=0.9, sheen=0.7)
holz = mat_basic("holz", rough=0.8, bump=(20, 0.6, 0.03))
glatt = mat_basic("glatt", rough=0.3, coat=0.6)
karotte = mat_basic("karotte", rough=0.5, sss=0.2, coat=0.15)
eyem = mat_basic("auge", rough=0.08, coat=1.0, spec=0.6)
mouthm = mat_basic("mund", rough=0.35, coat=0.4)
fluff = mat_hair("fluff", tip=1.15, root=0.75, rough=0.7)

from mathutils import noise as mn
def lumpy(U, k):
    n = np.array([noise_at(u * 1.7 + k) for u in U])
    return U * (1 + 0.035 * n)[:, None]
from mathutils import noise as mn
def noise_at(p):
    return mn.noise(Vector(p)) + 0.4 * mn.noise(Vector(p * 2.7))

HZ, HR = 1.45, 0.50
NECK = np.array([0, 0, 1.0])
def head(P, tl, C, t):
    w = 0.08 * np.clip((P[:, 2] - 1.75) / 0.6, 0, 1.2)       # Mütze und Bommel schwingen nach
    tt = tl - w
    P = turn(P, NECK, "z", C("hspin", tt))
    P = turn(P, NECK, "y", C("htilt", tt))
    return P + np.stack([0 * w, 0 * w, C("hlift", tl - 0.4 * w)], 1)

# Bauchkugel mit Füßen
U, F = sphere(120, 80)
V = lumpy(U, 3) * np.array([0.66, 0.60, 0.56]) + np.array([0, 0, 0.60])
V[:, 2] = np.maximum(V[:, 2], 0.05)
shade = smooth(0.7, 0.1, V[:, 2])[:, None]
Part(fig, "bauch", V, F, schnee, SNOW * (1 - 0.4 * shade) + BLUE * 0.4 * shade)
for s in (-1, 1):
    U2, F2 = sphere(60, 40)
    V = lumpy(U2, s) * np.array([0.21, 0.27, 0.15]) + np.array([s * 0.30, -0.30, 0.13])
    V[:, 2] = np.maximum(V[:, 2], 0.01)
    Part(fig, "fuss", V, F2, schnee, SNOW * 0.8 + BLUE * 0.2)
for z, y in ((0.80, -0.575), (0.57, -0.605)):
    U2, F2 = sphere(32, 20)
    V = U2 * np.array([0.062, 0.03, 0.062]) + np.array([0, y, z])
    Part(fig, "knopf", V, F2, glatt, srgb(0x2b3a67))

# Kopf
fig.parent = head
V = lumpy(U, 9) * np.array([HR * 1.06, HR, HR * 0.95]) + np.array([0, 0, HZ])
col = np.ones((len(V), 3)) * SNOW
for s in (-1, 1):
    d = np.hypot(V[:, 0] - s * 0.33, (V[:, 2] - 1.30) * 1.2)
    k = (smooth(0.14, 0.02, d) * (V[:, 1] < 0) * 0.8)[:, None]
    col = col * (1 - k) + PINK * k
kopf = Part(fig, "kopf", V, F, schnee, col)
bvh = fig.bvh(kopf)
def front(x, z, off=0.0):
    h = bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    return np.array([x, h[0].y - off, z])
Mouth(fig, bvh, 0, 1.225, 0.16, 0.13, mouthm, off=0.012, curve=0.42)
for s in (-1, 1):
    Eye(fig, front(s * 0.175, 1.475) + np.array([0, 0.05, 0]), 0.135, 0x2f7fd6, 0xf4f8ff, s, schnee, eyem, yaw=0.16)
    c = front(s * 0.19, 1.668, 0.03)
    q = np.linspace(-1, 1, 24)
    VV, FF = tube(np.stack([c[0] + q * 0.062, c[1] + 0.03 * q ** 2, c[2] - 0.025 * q ** 2 - s * q * 0.012], 1), 0.018 * np.sqrt(1.02 - q ** 2) + 0.003, 12)
    Part(fig, "braue", VV, FF, holz, srgb(0x6b4a2f), anim=lambda P, tl, C, t: P + np.array([0, 0, 0.035]) * (C("wide", tl) + 0.4 * C("joy", tl))[:, None])
# Karottennase mit Rillen
q = np.linspace(0, 1, 60)
n0 = front(0, 1.345, -0.06)
path = np.stack([0.03 * q ** 2, n0[1] - 0.34 * q, n0[2] + 0.03 * np.sin(q * 3)], 1)
VV, FF = tube(path, 0.078 * (1 - q) ** 0.7 * (1 + 0.05 * np.sin(q * 38)) + 0.012, 24)
k = np.repeat(q, 24)[:, None]
Part(fig, "nase", VV, FF, karotte, srgb(0xff7a1a) * (1 - 0.3 * k) + srgb(0xffa033) * 0.3 * k)

# Strickmütze: Bündchen und Kuppel mit Streifen, Bommel aus Wolle
nu, nv = 420, 150
u = np.linspace(0, 1, nu, endpoint=False)
v = np.linspace(0, 1, nv)
UU, VV_ = np.meshgrid(u, v)
th = VV_ * math.pi / 2 * 0.985
rad = np.cos(th) ** 0.8
h = knit(UU, VV_, 44, 15, 0.030) * (0.35 + 0.65 * rad)
rx = (0.445 * rad + h)
X = np.cos(UU * 2 * math.pi) * rx * 1.05
Y = np.sin(UU * 2 * math.pi) * rx
Z = 1.755 + 0.46 * np.sin(th) ** 1.0 + 0.0 * h
HUT = lambda P: turn(P, np.array([0, 0, 1.78]), "x", -0.20)
stripe = (np.floor((VV_ * 15 + np.abs((UU * 44) % 1 - 0.5) * 1.1) / 3) % 2)
cc = np.where(stripe[..., None] > 0, WHITE, RED)
Part(fig, "muetze", HUT(np.stack([X, Y, Z], -1).reshape(-1, 3)), grid_faces(nu, nv, True), wolle, cc.reshape(-1, 3))
nv2 = 60
UU, VV_ = np.meshgrid(u, np.linspace(0, 1, nv2))
al = (VV_ - 0.5) * 2 * 2.6
rib = 0.020 * np.abs(np.sin(UU * math.pi * 40)) ** 0.7
rx = 0.438 + (0.062 + rib) * np.cos(al)
Z = 1.755 + (0.08 + 0.3 * rib) * np.sin(al)
Part(fig, "bund", HUT(np.stack([np.cos(UU * 2 * math.pi) * rx * 1.05, np.sin(UU * 2 * math.pi) * rx, Z], -1).reshape(-1, 3)), grid_faces(nu, nv2, True), wolle, RED * 0.95)
U2, F2 = sphere(40, 28)
bo = Part(fig, "bommel", HUT(U2 * 0.10 + np.array([0, 0, 2.27])), F2, wolle, WHITE * 0.9)
Fur(fig, bo, 11000, lambda R: 0.09 + 0 * R[:, 0], lambda R: WHITE + 0 * R, fluff, comb=(0, 0, -0.08), clump=0.5, nclump=300, swing=0.05, npt=5, radius=0.0045)
fig.parent = None

# Schal: gestrickter Ring und zwei Enden
def knit_tube(path, rx, ry, ncol, nrow, nu, col_fn, name, anim=None, h=0.028):
    path = np.asarray(path)
    n = len(path)
    T = np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    closed = np.linalg.norm(path[0] - path[-1]) < 1e-6
    if closed:
        T[0] = T[-1] = (T[0] + T[-1]) / np.linalg.norm(T[0] + T[-1])
    B = np.tile([0, 0, 1.0], (n, 1)) if abs(T[0][2]) < 0.7 else np.tile([1.0, 0, 0], (n, 1))
    B = B - T * (T * B).sum(1)[:, None]
    B /= np.linalg.norm(B, axis=1)[:, None]
    A = np.cross(B, T)
    uu = np.linspace(0, 1, nu, endpoint=False)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    s /= s[-1]
    V, K = [], []
    for i in range(n):
        k = knit(uu, np.full(nu, s[i]), ncol, nrow, h)
        a = uu * 2 * math.pi
        end = 1 if closed else min(1, 6 * s[i] + 0.4, 12 * (1 - s[i]) + 0.4)
        V.append(path[i] + ((rx + k) * end * np.cos(a))[:, None] * A[i] + ((ry + k) * end * np.sin(a))[:, None] * B[i])
        K.append(np.tile(col_fn(s[i]), (nu, 1)))
    F = grid_faces(nu, n, True)
    if not closed:
        F = F + [tuple(range(nu))[::-1], tuple(range((n - 1) * nu, n * nu))]
    return Part(fig, name, np.concatenate(V), F, wolle, np.concatenate(K), anim=anim)

al = np.linspace(0, 2 * math.pi, 361)
ring = np.stack([0.40 * np.cos(al), 0.37 * np.sin(al), 0.985 + 0.03 * np.sin(al)], 1)
knit_tube(ring, 0.085, 0.10, 11, 44, 110, lambda s: WHITE if int(s * 44) % 11 < 3 else RED, "schal")
def swing(P, tl, C, t):
    w = np.clip((1.0 - P[:, 2]) / 0.45, 0, 1)
    a = 2.2 * (C("lean", tl) - C("lean", tl - 0.15)) + 5 * (C("dx", tl) - C("dx", tl - 0.05)) + 0.06 * np.sin(2 * np.pi * 2 * t / T_I + 1) * (C.mode == "idle")
    P = turn(P, np.array([0.2, -0.4, 1.0]), "y", a, w)
    P = P + np.stack([0 * w, -0.10 * w * C("hlift", tl) / 0.4, 0.25 * w * np.clip(C("hlift", tl - 0.05), 0, 1)], 1)
    return P
for dx, L, dy in ((0.0, 0.42, 0.0), (0.13, 0.33, -0.035)):
    q = np.linspace(0, 1, 120)
    path = np.stack([0.17 + dx + 0.05 * q, -0.40 - 0.24 * np.sin(q * 1.35) + dy, 1.0 - L * q], 1)
    knit_tube(path, 0.036, 0.085, 10, 11 if L > 0.4 else 9, 100, lambda s: WHITE if 0.62 < s < 0.86 else RED, "schalende", anim=swing)
    # Fransen
    e = path[-1]
    for i in range(5):
        VV, FF = tube(np.stack([e[0] + (i - 2) * 0.034 + 0 * q[::12], e[1] + 0 * q[::12], e[2] - 0.085 * q[::12]], 1), 0.012, 8)
        Part(fig, "franse", VV, FF, wolle, RED, anim=swing)

# Ast-Arme mit Fäustlingen
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.56, -0.05, 0.80])
    def an(P, tl, C, t, s=s, n=n, p0=p0):
        w = np.clip(np.linalg.norm(P - p0, axis=1) / 0.5, 0, 1)
        return turn(P, p0, "y", -s * C(n, tl - 0.06 * w), 0.8 + 0.2 * w)
    q = np.linspace(0, 1, 30)
    p1 = np.array([s * 0.93, -0.16, 0.92])
    path = p0 + (p1 - p0) * q[:, None] + np.stack([0 * q, 0 * q, -0.05 * np.sin(q * math.pi)], 1)
    VV, FF = tube(path, 0.032 * (1 + 0.12 * np.sin(q * 25)), 14)
    Part(fig, "ast", VV, FF, holz, srgb(0x7a4a26), anim=an)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    m0, m1 = p1 + d * 0.04, p1 + d * 0.15 + np.array([0, 0, 0.09])
    VV, FF = capsule(m0, m1, 0.095, 0.11, 60, 90)
    ul = np.tile(np.linspace(0, 1, 90, endpoint=False), len(VV) // 90)
    vl = np.repeat(np.linspace(0, 1, len(VV) // 90), 90)
    c0 = (m0 + m1) / 2
    VV = VV + (VV - c0) / np.linalg.norm(VV - c0, axis=1)[:, None] * knit(ul, vl, 14, 9, 0.02)[:, None]
    Part(fig, "faeustling", VV, FF, wolle, TEAL, anim=an)
    th0 = m0 + np.array([-s * 0.06, -0.04, 0.05])
    VV, FF = capsule(th0, th0 + np.array([-s * 0.06, -0.02, 0.09]), 0.042, 0.045)
    Part(fig, "daumen", VV, FF, wolle, TEAL, anim=an)
    al = np.linspace(0, 2 * math.pi, 41)
    e1 = np.cross(d, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    VV, FF = tube(p1 + 0.075 * (np.cos(al)[:, None] * e1 + np.sin(al)[:, None] * e2), 0.036, 12, caps=False)
    st = Part(fig, "stulpe", VV, FF, wolle, WHITE, anim=an)
    Fur(fig, st, 2500, lambda R: 0.035 + 0 * R[:, 0], lambda R: WHITE + 0 * R, fluff, comb=(0, 0, 0), clump=0.3, nclump=200, swing=0.03, npt=4)

# Schneeflocken
def flake():
    V, F = [], []
    for i in range(3):
        a = i * math.pi / 3
        q = np.linspace(-1, 1, 5)
        v, f = tube(np.stack([np.cos(a) * q, 0 * q, np.sin(a) * q], 1), 0.13, 6)
        F += [tuple(x + sum(map(len, V)) for x in ff) for ff in f]
        V.append(v)
    for i in range(6):
        a = i * math.pi / 3
        for b in (-0.8, 0.8):
            p = np.array([math.cos(a), 0, math.sin(a)]) * 0.55
            e = p + np.array([math.cos(a + b), 0, math.sin(a + b)]) * 0.38
            v, f = tube(np.linspace(p, e, 3), 0.10, 6)
            F += [tuple(x + sum(map(len, V)) for x in ff) for ff in f]
            V.append(v)
    return np.concatenate(V), F
FV, FF = flake()
leucht = mat_basic("leucht", rough=0.4, emit=0.7)
NB = 26
bits = Bits(fig, FV, FF, NB, leucht, [srgb(0xffffff), srgb(0xcfe6ff), srgb(0xe8f3ff)])
g = np.random.default_rng(5)
bx, by, bz, bs, bp_ = g.uniform(-1.3, 1.3, NB), np.where(np.arange(NB) % 3 == 0, -0.8, 0.5), g.random(NB), g.uniform(0.045, 0.085, NB), g.random(NB)
def fx(t, C):
    T = T_I if C.mode == "idle" else T_T
    k = (bz + t / T * (1 if C.mode == "idle" else 2)) % 1
    P = np.stack([bx + 0.09 * np.sin(2 * math.pi * (k * 2 + bp_)), by, 2.8 - 2.8 * k], 1)
    vis = smooth(0, 0.08, k) * smooth(1, 0.86, k)
    amt = (np.arange(NB) < 5) * 1.0
    if C.mode == "tap":
        amt = np.maximum(amt, float(C("snow", t)))
    bits.set(P, bs * vis * amt, bp_ * 6 + k * 3, k * 5 + bp_ * 9)
fig.fx = fx

if __name__ == "__main__":
    stage(samples=int(os.environ.get("SPP", 12)), height=3.1, cam_z=1.33)
    main(fig, C, os.environ.get("OUT", "/home/claude/out/schneemann"))
