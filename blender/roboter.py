"""Bip: Tippen: Robotertanz mit eckigen Bewegungen, der Kopf fährt auf der Feder hoch und dreht sich, das Gesicht leuchtet."""
from kit import *
def eckig(stufen, T):
    """Werte, die schnell umschalten und dann halten"""
    p = [(0, 0)]
    for t, v in stufen:
        p += [(t - 0.05, p[-1][1]), (t + 0.05, v)]
    return p + [(T, p[-1][1])]
TT = 3.0
B_ = [0.20 + 0.28 * i for i in range(9)]
tap = {"yaw": eckig(list(zip(B_[:4] + [1.32], (0.42, -0.42, 0.42, -0.42, 0))), TT),
       "htilt": eckig(list(zip(B_, (-0.22, 0.22, -0.22, 0.22, 0, 0, 0.18, -0.18, 0))), TT),
       "armL": eckig(list(zip(B_, (1.6, 0.0, 0.9, 1.6, 0.2, 1.7, 0.4, 1.7, 0))), TT),
       "armR": eckig(list(zip(B_, (0.0, 1.6, 1.6, 0.9, 0.2, 1.7, 1.7, 0.4, 0))), TT),
       "hlift": [(0, 0), (1.22, 0), (1.42, 0.26), (1.62, 0.33), (1.85, 0.22), (2.02, 0), (2.08, -0.03), (2.16, 0.02), (2.25, 0), (TT, 0)],
       "hspin": [(0, 0), (1.30, 0), (1.95, 6.283), (TT, 6.283)],
       "squash": [(0, 0)] + [p for b in B_[:4] for p in ((b - 0.03, 0.015), (b + 0.06, -0.06), (b + 0.15, 0.02))] + [(1.24, -0.08), (1.42, 0.04), (1.9, 0), (2.05, -0.10), (2.2, 0.03), (2.4, 0), (TT, 0)],
       "jump": [(0, 0), (TT, 0)], "lean": [(0, 0), (TT, 0)], "nod": [(0, 0), (TT, 0)],
       "open": [(0, 0), (0.18, 0.1)] + [(b + d, v) for b in B_[:4] for d, v in ((0.02, 0.8), (0.18, 0.2))] + [(1.40, 1.0), (1.95, 0.8), (2.12, 0.4), (2.25, 0.9), (2.36, 0.5), (2.47, 0.9), (2.6, 0.4), (2.8, 0), (TT, 0)],
       "joy": [(0, 0), (0.15, 0), (0.22, 1), (1.25, 1), (1.36, 0), (2.05, 0), (2.14, 1), (2.68, 1), (2.80, 0), (TT, 0)],
       "wide": [(0, 0), (1.26, 0), (1.42, 1), (1.95, 0.8), (2.08, 0), (TT, 0)]}
C, fig = start(tap, {"htilt": [(0.07, 1, 0.1)], "lean": [(0.02, 1, 0)]}, T=TT)
HB, DB, OR, ME = srgb(0x8fd0f2), srgb(0x3f7fb8), srgb(0xff8a2e), srgb(0x9fb0c4)
def kiste(name, c, s, mat, col, n=4.5, anim=None, nu=110, nv=80, R=None):
    U, F = sphere(nu, nv)
    V = U / (np.abs(U) ** n).sum(1)[:, None] ** (1 / n) * s
    if R is not None: V = V @ R.T
    return Part(fig, name, V + c, F, M[mat], col, anim=anim)
def wellrohr(name, path, r, col, anim=None):
    q = np.arange(len(path))
    return pipe(fig, name, path, r * (1 + 0.16 * np.sin(q * 1.6)), "filz", col, anim, 18)
rk = kiste("rumpf", (0, 0, 0.72), (0.46, 0.38, 0.36), "lack", HB)
bb = fig.bvh(rk)
vor = lambda x, z, off=0: np.array([x, bb.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0].y - off, z])
kiste("brustplatte", vor(0, 0.72, -0.012), (0.30, 0.035, 0.23), "vinyl", srgb(0xf3f7fc), 5)
# Herzlicht, Knöpfe
h_ = np.linspace(0, 2 * math.pi, 60, endpoint=False)
HV = np.stack([16 * np.sin(h_) ** 3, 0 * h_, 13 * np.cos(h_) - 5 * np.cos(2 * h_) - 2 * np.cos(3 * h_) - np.cos(4 * h_)], 1) / 17 * 0.085
rows = [np.concatenate([HV * q + [0, -0.045 * math.sqrt(max(0, 1 - q ** 2)), 0]]) for q in np.linspace(1, 0.01, 10)]
herz = Part(fig, "herz", np.concatenate(rows) + vor(-0.12, 0.75, 0.03), grid_faces(60, 10, True), M["leucht"], srgb(0xff4f6e))
def puls(P, tl, C, t):
    c = herz.V.mean(0)
    f = 1 + 0.14 * max(0, math.sin(phase(C, t, 4 if C.mode == "idle" else 8)))
    return (P - c) * f + c
herz.anim = puls
for i, h in enumerate((0xffd43b, 0x5fd36a, 0x5fc0ff)):
    ell(fig, "knopf", vor(0.13, 0.86 - 0.12 * i, 0.03), (0.042, 0.025, 0.042), "leucht", srgb(h) * 0.9, nu=24, nv=16)
for s, n in ((-1, "armL"), (1, "armR")):
    wellrohr("bein", np.stack([np.full(26, s * 0.20), np.zeros(26), np.linspace(0.42, 0.14, 26)], 1), 0.08, ME)
    kiste("fuss", (s * 0.22, -0.08, 0.10), (0.18, 0.26, 0.10), "lack", OR, 3.5, nu=60, nv=40)
    p0 = np.array([s * 0.46, 0, 0.90])
    an = arm_anim(n, p0, s, 0.3)
    ell(fig, "schulter", p0, 0.105, "lack", OR)
    q = np.linspace(0, 1, 34)[:, None]
    p1 = p0 + [s * 0.24, -0.08, -0.26]
    wellrohr("arm", p0 + (p1 - p0) * q, 0.062, ME, an)
    ell(fig, "hand", p1 + [s * 0.03, -0.01, -0.03], 0.10, "lack", HB, an)
    for w in (-0.8, 0.8):
        d = rot("y", w) @ ((p1 - p0) / np.linalg.norm(p1 - p0))
        pill(fig, "greifer", p1 + d * 0.09 + [s * 0.03, -0.01, -0.03], p1 + d * 0.17 + (p1 - p0) * 0.15 + [s * 0.03, -0.01, -0.03], 0.036, 0.03, "lack", OR, an, 14)
# Federhals
NK = np.array([0, 0, 1.12])
def kopf(P, tl, C, t):
    P = turn(P, NK, "z", C("hspin", tl)); P = turn(P, NK, "y", C("htilt", tl))
    return P + np.stack([0 * tl, 0 * tl, C("hlift", tl)], 1)
def feder(P, tl, C, t):
    k = np.clip((P[:, 2] - 1.03) / 0.14, 0, 1)
    P = turn(P, NK, "y", C("htilt", tl), k)
    return P + np.stack([0 * k, 0 * k, k * C("hlift", tl)], 1)
q = np.linspace(0, 1, 200)
pipe(fig, "feder", np.stack([0.11 * np.cos(q * 2 * math.pi * 4), 0.11 * np.sin(q * 2 * math.pi * 4), 1.03 + 0.16 * q], 1), 0.02, "gold", srgb(0xc9d4e4), feder, 10)
fig.parent = kopf
kk = kiste("kopf", (0, 0, 1.56), (0.60, 0.42, 0.40), "lack", HB, nu=150, nv=100)
kiste("rahmen", (0, -0.385, 1.555), (0.49, 0.06, 0.305), "lack", DB, 5)
for s in (-1, 1):
    ell(fig, "ohr", (s * 0.62, 0, 1.56), (0.075, 0.14, 0.14), "lack", OR)
    ell(fig, "schraube", (s * 0.70, 0, 1.56), (0.04, 0.07, 0.07), "gold", ME)
def ant(P, tl, C, t):
    w = np.clip((P[:, 2] - 1.95) / 0.3, 0, 1)
    return turn(P, np.array([0, 0, 1.95]), "y", 0.10 * math.sin(phase(C, t, 2)) + np.clip(1.6 * (C("htilt", tl - 0.09) - C("htilt", tl)), -0.5, 0.5), w)
q = np.linspace(0, 1, 20)
pipe(fig, "antenne", np.stack([0 * q, 0 * q, 1.93 + 0.22 * q], 1), 0.022, "gold", ME, ant)
ell(fig, "antennenfuss", (0, 0, 1.95), (0.10, 0.10, 0.05), "lack", OR)
lampe = ell(fig, "lampe", (0, 0, 2.21), 0.075, "leucht", srgb(0xff5a4a), ant)
# Bildschirm-Gesicht: leuchtende Augen und Mund als Farbe je Punkt
nx, nz = 240, 150
x, z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz))
e = (np.abs(x) ** 6 + np.abs(z) ** 6) ** (1 / 6)
m = np.maximum(np.abs(x), np.abs(z))
sk = np.where(e > 1e-6, m / np.maximum(e, 1e-6), 1)
SX, SZ = x * sk * 0.425, z * sk * 0.245
SV = np.stack([SX, -0.452 - 0.018 * (1 - (x ** 2 + z ** 2) / 2), SZ + 1.555], -1).reshape(-1, 3)
sch = Part(fig, "schirm", SV, grid_faces(nx, nz), M["leucht"], (0, 0, 0))
def schirm(P, tl, C, t):
    lid, joy, wide, op = (float(C(k, t)) for k in ("lid", "joy", "wide", "open"))
    lx, lz = 0.05 * float(C("lookx", t)) / 0.27, 0.0
    px, pz = SX.ravel(), SZ.ravel()
    an = np.zeros(len(px))
    for s in (-1, 1):
        dx, dz = px - s * 0.185 - lx, pz - 0.055
        ry = 0.088 * (1 + 0.18 * wide) * max(0.10, 1 - lid)
        rx = 0.066 * (1 + 0.12 * wide)
        auge = ((np.abs(dx) / rx) ** 2.6 + (np.abs(dz) / ry) ** 2.6) ** (1 / 2.6)
        a1 = smooth(1.08, 0.94, auge)
        glanz = smooth(0.026, 0.018, np.hypot(dx - 0.022, dz - 0.03)) * (lid < 0.4)
        a1 = a1 * (1 - glanz)
        bogen = smooth(0.021, 0.013, np.abs(np.hypot(dx, dz + 0.035) - 0.075)) * smooth(-0.028, -0.012, dz)
        an = np.maximum(an, a1 * (1 - joy) + bogen * joy)
    w = 0.105
    u = np.clip((px - lx) / w, -1, 1)
    top = -0.115 + 0.045 * u ** 2
    bot = top - 0.018 - 0.085 * max(op, 0) * np.sqrt(1 - u ** 2)
    mund = smooth(0.008, -0.002, np.maximum(np.maximum(pz - top, bot - pz), (np.abs(px - lx) - w)))
    an = np.maximum(an, mund)
    zeile = 0.90 + 0.10 * np.sin(pz * 420)
    col = srgb(0x0a1626) + an[:, None] * srgb(0x4ff0ff) * 1.5 * zeile[:, None]
    for s in (-1, 1):
        d = np.hypot(px - s * 0.31, (pz + 0.075) * 1.3)
        col = col + (smooth(0.055, 0.02, d) * 0.55)[:, None] * srgb(0xff5f9a)
    sch.set_col(col)
    n = 2 if C.mode == "idle" else 9
    f = 0.35 + 1.5 * max(0, math.sin(phase(C, t, n)))
    lampe.set_col(srgb(0xff4a3a) * f)
    return P
sch.anim = schirm
fig.parent = None
if __name__ == "__main__":
    los(fig, C, "roboter", 3.0, 1.27)
