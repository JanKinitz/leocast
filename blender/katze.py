"""Mimi: Kätzchen. Tippen: streckt sich lang, gähnt, macht sich klein, legt den Schwanz um sich und schnurrt."""
from kit import *
tap = {"open": [(0, 0), (0.2, 0.05), (0.55, 0.75), (0.85, 0.8), (1.1, 0.05), (3.4, 0)], "grin": [(0, 0), (0.6, -0.2), (1.1, 0), (2.6, 0.25), (3.4, 0)],
       "lid": [(0, 0), (0.45, 0.8), (0.95, 0.8), (1.2, 0.25), (3.4, 0)], "wide": [(0, 0), (3.4, 0)],
       "joy": [(0, 0), (1.35, 0), (1.65, 1), (2.75, 1), (3.0, 0), (3.4, 0)],
       "squash": [(0, 0), (0.25, -0.05), (0.65, 0.17), (0.95, 0.15), (1.45, -0.17)] + [(1.6 + 0.15 * i, -0.17 + 0.014 * (i % 2)) for i in range(8)] + [(3.1, 0.01), (3.4, 0)],
       "nod": [(0, 0), (0.65, -0.12), (1.0, -0.1), (1.5, 0.10), (2.7, 0.08), (3.4, 0)], "lean": [(0, 0), (0.7, 0.05), (1.5, -0.05), (2.1, 0.05), (2.7, -0.03), (3.4, 0)],
       "armL": [(0, 0), (0.3, -0.1), (0.7, 1.0), (0.95, 0.9), (1.4, -0.2), (2.8, -0.2), (3.4, 0)], "armR": [(0, 0), (0.3, -0.1), (0.7, 1.0), (0.95, 0.9), (1.4, -0.2), (2.8, -0.2), (3.4, 0)],
       "ohr": [(0, 0), (0.5, 0.25), (0.9, 0.2), (1.4, -0.05), (1.9, 0.12), (2.0, -0.05), (3.4, 0)], "schwanz": [(0, 0), (0.9, 0.0), (1.6, 1), (2.7, 1), (3.4, 0)]}
C, fig = start(tap, {"ohr": [(0.05, 2, 0.1)]}, T=3.4)
GR, HE, W, ROSA = srgb(0xf0a35c), srgb(0xffd9a6), srgb(0xfffaf2), srgb(0xff9fb0)
def tiger(R, c, z0, f=17):
    s = smooth(0.35, 0.75, np.sin((R[:, 2] - z0) * f * 2 + 1.6 * np.sin(R[:, 0] * 6))) * smooth(0.12, 0.28, np.abs(R[:, 0]))
    return c * (1 - 0.6 * s[:, None]) + srgb(0xc96f2c) * 0.6 * s[:, None]
V, F = lathe([0.05, 0.08, 0.25, 0.55, 0.85, 1.05], [0.004, 0.36, 0.50, 0.44, 0.31, 0.10], 80, 60, 0.92)
b = Part(fig, "bauch", V, F, M["haut"], GR * 0.6)
flausch(fig, b, 25000, 0.085, lambda R: np.where(((np.hypot(R[:, 0] / 0.25, (R[:, 2] - 0.60) / 0.36) < 1) & (R[:, 1] < 0))[:, None], W, tiger(R, GR * 0.5 + HE * 0.5, 0)), clump=0.5, nclump=1000, comb=(0, 0, -0.6), npt=5)
k = ell(fig, "kopf", (0, -0.05, 1.30), (0.53, 0.44, 0.43), "haut", GR * 0.6, nu=100, nv=70)
G = Gesicht(fig, k, 0.205, 1.36, 0.155, 0x4fa64a, 0xe39a55, mz=1.065, mw=0.105, mh=0.15, off=0.05, brow=None, curve=0.55)
def kc(R):
    c = GR * 0.5 + HE * 0.5
    c = np.array(np.broadcast_to(c, R.shape), float)
    st = (smooth(0.3, 0.7, np.sin(R[:, 0] * 34 + math.pi / 2)) * smooth(1.52, 1.60, R[:, 2]) * (np.abs(R[:, 0]) < 0.24))[:, None]
    se = (smooth(0.3, 0.7, np.sin((R[:, 2] - 1.2) * 34)) * smooth(0.36, 0.44, np.abs(R[:, 0])))[:, None]
    m = np.maximum(st, se) * 0.65
    c = c * (1 - m) + srgb(0xc96f2c) * m
    s = (smooth(1.05, 0.9, np.hypot(R[:, 0] / 0.24, (R[:, 2] - 1.12) / 0.15)) * (R[:, 1] < 0))[:, None]
    return blush(R, c * (1 - s) + W * s, [(-.36, 1.20), (.36, 1.20)], 0.10, 0xff8f95)
flausch(fig, k, 34000, lambda R: Gesicht.frei(R, (0.075 + 0.05 * smooth(0.40, 0.50, np.abs(R[:, 0])) * smooth(1.35, 1.2, R[:, 2])) * (0.32 + 0.68 * smooth(0.8, 1.25, np.hypot(R[:, 0] / 0.25, (R[:, 2] - 1.11) / 0.18))), 0.205, 1.36, 0.155), kc, clump=0.5, nclump=1500, comb=lambda R: np.stack([R[:, 0] * 0.6, 0 * R[:, 0], -0.25 + 0 * R[:, 0]], 1), npt=5, mask=G.mask(0.03))
for s, n in ((-1, "armL"), (1, "armR")):
    m = ell(fig, "schnute", G.front(s * 0.065, 1.165, -0.012), (0.085, 0.07, 0.055), "haut", W)
    flausch(fig, m, 5000, 0.02, W, nclump=2200)
    for i in (-1, 0, 1):
        q = np.linspace(0, 1, 10)
        pipe(fig, "schnurrhaar", G.front(s * 0.13, 1.165 + 0.025 * i, 0.06) + np.stack([s * 0.30 * q, 0 * q, 0.06 * i * q - 0.03 * q ** 2], 1), 0.004, "haut", srgb(0xffffff), nu=6)
    p0 = np.array([s * 0.31, 0.0, 1.60])
    def ohr(P, tl, C, t, p0=p0, s=s):
        return turn(P, p0, "y", s * C("ohr", tl - 0.03), np.clip((P[:, 2] - p0[2]) / 0.25, 0, 1))
    V, F = lathe([-0.08, 0.0, 0.14, 0.27, 0.34], [0.15, 0.165, 0.115, 0.045, 0.006], 40, 34)
    V = V * [1, 0.45, 1] @ rot("y", s * 0.30).T + p0
    o = Part(fig, "ohr", V, F, M["haut"], GR * 0.6, anim=ohr)
    flausch(fig, o, 7000, 0.045, GR * 0.6 + HE * 0.4, nclump=500, comb=(0, 0, 0.3))
    V, F = lathe([0.0, 0.03, 0.12, 0.22, 0.27], [0.01, 0.10, 0.075, 0.025, 0.004], 30, 24)
    Part(fig, "ohrinnen", V * [1, 0.35, 1] @ rot("y", s * 0.30).T + p0 + [0, -0.085, 0.0], F, M["haut"], ROSA, anim=ohr)
    p0 = np.array([s * 0.26, -0.26, 0.66]); p1 = np.array([s * 0.20, -0.42, 0.26])
    an = arm_anim(n, p0, s)
    a = pill(fig, "pfote", p0, p1, 0.095, 0.10, "haut", GR * 0.6, an)
    flausch(fig, a, 7500, 0.055, lambda R: np.where((R[:, 2] < 0.33)[:, None], W, GR * 0.5 + HE * 0.5), nclump=380, comb=(0, 0, -0.5))
    f = ell(fig, "fuss", (s * 0.36, -0.26, 0.11), (0.15, 0.24, 0.11), "haut", W)
    flausch(fig, f, 6000, lambda R: 0.05 * smooth(0, 0.05, R[:, 2]), W, nclump=350, comb=(0, -0.3, -0.2))
ell(fig, "nase", G.front(0, 1.225, 0.05), (0.042, 0.032, 0.030), "vinyl", srgb(0xff7f95))
# Schwanz: Pfad wandert von „hoch“ nach „um die Pfoten gelegt“
n_, nr = 44, 18
q = np.linspace(0, 1, n_)
def sch(C, t):
    f = float(C("schwanz", t)); w = 0.10 * math.sin(phase(C, t, 2))
    hoch = np.stack([0.34 + 0.52 * np.sin(q * 2.0) + w * q ** 1.5, 0.30 + 0.05 * q, 0.22 + 0.95 * q ** 1.3 + 0.10 * np.sin(q * 3)], 1)
    a = -0.2 - 2.0 * q
    um = np.stack([0.66 * np.cos(a) + 0.06, 0.62 * np.sin(a) + 0.02, 0.15 + 0.02 * np.sin(q * 6 + 8 * w)], 1)
    um[:, 0] += 0.0; um = um * [1, 1, 1]
    return hoch * (1 - f) + um * f
rad = 0.085 * np.sqrt(np.clip(1.02 - q ** 8, 0.02, 1)) * (0.9 + 0.2 * q)
class _Schwanz(Part): pass
Lp = sch(C, 0.0)
SV, SF = tube(Lp, rad, nr)
al = np.linspace(0, 2 * math.pi, nr, endpoint=False)
C.mode = "idle"
def rahmen(p):
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    A = np.cross(T, np.array([0, 1.0, 0.15])); A /= np.linalg.norm(A, axis=1)[:, None]
    return T, A, np.cross(T, A)
P0 = sch(C, 0.0); T0, A0, B0 = rahmen(P0)
def biegen(P, tl, C, t):         # jeden Punkt an den nächsten Pfadpunkt binden und mitnehmen
    key = id(P) if len(P) == n_ * nr else len(P)
    if key not in biegen.c:
        i = cKDTree(P0).query(P)[1]; d = P - P0[i]
        biegen.c[key] = (i, (d * T0[i]).sum(1), (d * A0[i]).sum(1), (d * B0[i]).sum(1))
    i, a, b_, c = biegen.c[key]
    p = sch(C, t); T, A, B = rahmen(p)
    return p[i] + a[:, None] * T[i] + b_[:, None] * A[i] + c[:, None] * B[i]
biegen.c = {}
V = (P0[:, None] + rad[:, None, None] * (np.cos(al)[None, :, None] * A0[:, None] + np.sin(al)[None, :, None] * B0[:, None])).reshape(-1, 3)
p = Part(fig, "schwanz", V, grid_faces(nr, n_, True) + [tuple(range(nr))[::-1], tuple(range((n_ - 1) * nr, n_ * nr))], M["haut"], GR * 0.6, anim=biegen)
Lq = cKDTree(P0)
flausch(fig, p, 11000, 0.075, lambda R: np.where((q[Lq.query(R)[1]] > 0.84)[:, None], W, np.where((np.sin(q[Lq.query(R)[1]] * 40) > 0.4)[:, None], srgb(0xd58140), GR * 0.5 + HE * 0.5)), nclump=420, comb=(0, 0, 0.1), npt=4, swing=0.0)
if __name__ == "__main__":
    los(fig, C, "katze", 2.9, 1.15)
