"""Fluffi: Wolke. Tippen: drückt sich zusammen, lässt es leise regnen, unten wächst eine Blume, dann lächelt sie."""
from kit import *
tap = {"open": [(0, 0), (0.4, 0.1), (0.8, 0.3), (1.8, 0.25), (2.1, 0.1), (3.4, 0)], "grin": [(0, 0), (0.7, -0.5), (1.8, -0.4), (2.2, 0.4), (3.4, 0)],
       "joy": [(0, 0), (1.95, 0), (2.2, 1), (2.8, 1), (3.0, 0), (3.4, 0)], "lid": [(0, 0), (0.35, 0.8), (0.65, 0.3), (1.8, 0.3), (2.0, 0), (3.4, 0)],
       "wide": [(0, 0), (3.4, 0)], "lookz": [(0, 0), (0.8, -0.3), (1.8, -0.35), (2.1, 0), (3.4, 0)], "lookx": [(0, 0), (0.8, -0.2), (1.8, -0.25), (2.1, 0), (3.4, 0)],
       "druck": [(0, 0), (0.4, -0.12), (0.75, 0.05), (1.0, -0.03), (1.5, 0.02), (2.0, 0), (3.4, 0)], "lean": [(0, 0), (0.9, -0.04), (1.8, -0.03), (2.3, 0.03), (3.4, 0)],
       "regen": [(0, 0), (0.5, 0), (0.7, 1), (1.6, 1), (1.9, 0), (3.4, 0)], "blume": [(0, 0), (1.0, 0), (1.9, 1.06), (2.1, 1), (2.85, 1), (3.25, 0), (3.4, 0)],
       "armL": [(0, 0), (0.4, -0.3), (0.8, 0.5), (1.8, 0.4), (2.3, 0.7), (3.4, 0)], "armR": [(0, 0), (0.4, -0.3), (0.8, 0.5), (1.8, 0.4), (2.3, 0.7), (3.4, 0)]}
C, fig = start(tap, {"squash": [], "jump": [(0.045, 2, 0.2)], "yaw": [(0.10, 1, 0)], "druck": [(0.015, 2, 0.5)]}, T=3.4)
ZC = np.array([0, 0, 1.62])
def druck(P, tl, C, t):
    k = C("druck", tl)
    return (P - ZC) * np.stack([1 - 0.6 * k, 1 - 0.6 * k, 1 + k], 1) + ZC
fig.parent = druck
# eine glatte Hülle um mehrere Kugeln
K = [((0, 0, 0), .56), ((-0.52, 0.02, -0.12), .40), ((0.54, 0.02, -0.10), .42), ((-0.28, 0.02, 0.30), .42), ((0.26, 0.04, 0.36), .46), ((-0.86, 0.04, -0.20), .26), ((0.88, 0.04, -0.20), .27), ((0, 0.25, 0.1), .5), ((-0.25, -0.12, -0.26), .36), ((0.27, -0.12, -0.26), .36)]
U, F = sphere(200, 130)
R_ = []
for c, r in K:
    c = np.array(c, float)
    b_ = U @ c; d = b_ ** 2 - (c @ c - r * r)
    R_.append(np.where(d > 0, b_ + np.sqrt(np.maximum(d, 0)), 0))
R_ = np.maximum(np.array(R_), 1e-3)
rad = (R_ ** 14).sum(0) ** (1 / 14)
V = U * rad[:, None]
V[:, 2] = np.where(V[:, 2] < -0.42, -0.42 + (V[:, 2] + 0.42) * 0.4, V[:, 2])
V = V + ZC
k = smooth(1.75, 1.15, V[:, 2])[:, None]
b = Part(fig, "wolke", V, F, M["weich"], blush(V, srgb(0xffffff) * (1 - 0.55 * k) + srgb(0xa9c0f5) * 0.55 * k, [(-.36, 1.50), (.36, 1.50)], 0.12))
Gesicht(fig, b, 0.205, 1.68, 0.150, 0x3f86d8, 0xeef2ff, mz=1.435, mw=0.14, mh=0.14, lidmat="weich", brow=0x8fa3dc)
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.52, -0.36, 1.36])
    pill(fig, "arm", p0, p0 + [s * 0.12, -0.10, -0.14], 0.085, 0.08, "weich", srgb(0xf2f5ff), arm_anim(n, p0, s, 0.2))
fig.parent = None
fest = lambda P, tl, C, t: P
def frei(p): p.free = True; return p
# Hügelchen und Blume
def huegel(V):
    k = smooth(0.02, 0.20, V[:, 2])[:, None]
    return srgb(0x4a9a3f) * (1 - k) + srgb(0x7fcf5a) * k
V, F = lathe([0.20, 0.18, 0.09, 0.0], [0.004, 0.24, 0.50, 0.62], 70, 30, 0.75)
p = frei(Part(fig, "huegel", V, F, M["haut"], huegel(V), anim=fest))
f = flausch(fig, p, 9000, lambda R: 0.07 * smooth(0.0, 0.05, R[:, 2]), lambda R: huegel(R), comb=(0, 0, 0.5), clump=0.6, nclump=600, swing=0.0)
FUSS = np.array([0.0, -0.10, 0.15])
def wachs(P, tl, C, t):
    g = max(0.0, float(C("blume", t)))
    P = FUSS + (P - FUSS) * max(g, 0.001)
    w = np.clip((P[:, 2] - 0.15) / 0.6, 0, 1)
    return turn(P, FUSS, "y", 0.10 * math.sin(phase(C, t, 2)) , w)
q = np.linspace(0, 1, 30)
frei(pipe(fig, "stiel", FUSS + np.stack([0.03 * np.sin(q * 3), 0 * q, 0.56 * q], 1), 0.022, "vinyl", srgb(0x5fb545), wachs, 10))
for s in (-1, 1):
    U, F = sphere(30, 18)
    P = (U * [0.13, 0.02, 0.055] + [s * 0.12, 0, 0]) @ rot("y", -s * 0.5).T + FUSS + [0.02, 0, 0.20]
    frei(Part(fig, "blatt", P, F, M["vinyl"], srgb(0x6cc24f), anim=wachs))
KB = FUSS + [0.004, -0.03, 0.60]
for i in range(7):
    a = 2 * math.pi * i / 7
    U, F = sphere(30, 20)
    P = (U * [0.075, 0.035, 0.105] + [0, 0, 0.125]) @ rot("y", a).T + KB
    frei(Part(fig, "bluete", P, F, M["weich"], srgb(0xff8fbf) * 0.85 + 0.15 * smooth(0.2, 0.05, np.linalg.norm(P - KB, axis=1))[:, None], anim=wachs))
frei(ell(fig, "mitte", KB + [0, -0.03, 0], (0.07, 0.04, 0.07), "vinyl", srgb(0xffd23f), wachs, nu=30, nv=20))
# Regentropfen
V, F = lathe([-0.5, -0.45, -0.2, 0.25, 1.0], [0.004, 0.22, 0.42, 0.24, 0.01], 16, 14)
N = 24
bits = Bits(fig, V, F, N, M["lack"], [srgb(0x6fc0ff), srgb(0x9ad6ff)])
g = np.random.default_rng(7)
bx, by, bp = g.uniform(-0.75, 0.75, N), g.uniform(-0.45, 0.2, N), g.random(N)
def fx(t, C):
    a = float(C("regen", t)) if C.mode == "tap" else 0.0
    k = (bp + t / 0.85) % 1
    z = 1.22 - 1.12 * k ** 1.4
    bits.set(np.stack([bx, by, z], 1), 0.062 * a * smooth(0, 0.1, k) * smooth(1.0, 0.93, k), 0 * k)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "wolke", 2.85, 1.20)
