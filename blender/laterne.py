"""Lumi: Papierlaterne am Stab. Tippen: das Licht wächst warm an, sie pendelt sanft, kleine Lichtpünktchen steigen auf."""
from kit import *
tap = {"open": [(0, 0), (0.5, 0.1), (0.9, 0.45), (1.3, 0.3), (1.7, 0.1), (3.6, 0)], "grin": [(0, 0), (0.9, 0.2), (2.8, 0.4), (3.6, 0)],
       "joy": [(0, 0), (1.55, 0), (1.85, 1), (2.8, 1), (3.05, 0), (3.6, 0)], "lid": [(0, 0), (0.3, 0.9), (0.6, 0.8), (0.9, 0), (3.6, 0)], "wide": [(0, 0), (0.75, 0), (1.0, 0.7), (1.5, 0), (3.6, 0)],
       "roll": [(0, 0), (0.45, 0.05), (1.0, -0.15), (1.6, 0.16), (2.2, -0.12), (2.75, 0.06), (3.2, -0.015), (3.6, 0)],
       "licht": [(0, 0), (0.3, -0.35), (1.0, 1.0), (1.5, 0.8), (2.0, 1.0), (2.6, 0.85), (3.3, 0), (3.6, 0)],
       "armL": [(0, 0), (0.9, 0.7), (1.6, 0.4), (2.6, 0.5), (3.6, 0)], "armR": [(0, 0), (0.9, 0.7), (1.6, 0.4), (2.6, 0.5), (3.6, 0)]}
C, fig = start(tap, {"squash": [], "lean": [], "nod": [], "yaw": [(0.10, 1, 0.2)], "roll": [(0.05, 1, 0)], "licht": [(0.10, 2, 0), (0.05, 5, 0.3)]}, T=3.6, rollh=2.38)
papier = mat_basic("papier", rough=0.7, sss=0.4, emit=0.42)
ZC = 1.12
U, F = sphere(170, 150)
rip = np.abs(np.sin(np.arccos(np.clip(U[:, 2], -1, 1)) * 11))
V = U * [0.70, 0.62, 0.64] * (1 - 0.035 * (1 - rip ** 0.6))[:, None] + [0, 0, ZC]
d = np.linalg.norm((V - [0, 0, ZC - 0.10]) * [1, 0.6, 1.1], axis=1)
k = smooth(0.15, 0.72, d)[:, None]
grund = srgb(0xffd672) * (1 - k) + srgb(0xff8340) * k
grund = grund * (0.84 + 0.16 * rip[:, None] ** 0.6)
def stern_(x, z, r, phi=0.3):
    dx, dz = V[:, 0] - x, V[:, 2] - z
    an = np.arctan2(dz, dx) + phi; q = np.abs(((an / (2 * math.pi) * 5) % 1) - 0.5) * 2
    return smooth(1.08, 0.94, np.hypot(dx, dz) / (r * (0.48 + 0.52 * q ** 1.3)))
hell = np.zeros(len(V))
for x, z, r, p in ((-0.40, 1.46, .10, .3), (0.43, 1.42, .085, .9), (-0.50, 0.90, .07, 1.5), (0.49, 0.86, .09, .1), (0.02, 1.62, .075, .6)):
    hell = np.maximum(hell, stern_(x, z, r, p) * (V[:, 1] < 0))
mond = smooth(0.10, 0.09, np.hypot(V[:, 0] - 0.30, V[:, 2] - 0.70)) * smooth(0.078, 0.088, np.hypot(V[:, 0] - 0.345, V[:, 2] - 0.725)) * (V[:, 1] < 0)
hell = np.maximum(hell, mond)[:, None]
grund = grund * (1 - hell) + srgb(0xfff6c8) * 1.15 * hell
grund = blush(V, grund, [(-.33, 1.06), (.33, 1.06)], 0.11, 0xff5f55, 0.6)
b = Part(fig, "laterne", V, F, papier, grund)
G = Gesicht(fig, b, 0.19, 1.23, 0.145, 0x8a4a1a, 0xffb25c, mz=0.985, mw=0.15, mh=0.15, lidmat="weich", brow=0xb8541e, off=0.014)
def glueh(P, tl, C, t):
    f = float(C("licht", t))
    b.set_col(grund * (1.0 + 0.75 * f) * np.array([1.0, 1.0 + 0.05 * f, 1.0]))
    return P
b.anim = glueh
for z0, s in ((ZC + 0.62, 1), (ZC - 0.62, -1)):
    V, F = lathe([-0.05, -0.05, 0.0, 0.05, 0.07], [0.20, 0.255, 0.26, 0.23, 0.10], 60, 24, 0.9)
    Part(fig, "kappe", V * [1, 1, s] + [0, 0, z0], F, M["lack"], srgb(0x3a4aa8))
q = np.linspace(0, 1, 40)
al = math.pi * q
pipe(fig, "buegel", np.stack([0.22 * np.cos(al), 0 * al, ZC + 0.66 + 0.42 * np.sin(al)], 1), 0.018, "gold", srgb(0xffc531))
ell(fig, "oese", (0, 0, 2.21), (0.035, 0.035, 0.035), "gold", srgb(0xffc531), nu=20, nv=14)
pipe(fig, "schnur", np.stack([0 * q, 0 * q, 2.21 + 0.17 * q], 1), 0.010, "filz", srgb(0xfff2d8), nu=8)
p = pipe(fig, "stab", np.stack([-0.10 + 1.30 * q, 0.02 + 0.10 * q, 2.42 - 0.36 * q], 1), 0.038 * np.sqrt(np.clip(1 - np.abs(2 * q - 1) ** 20, 0.05, 1)), "holz", srgb(0x9a6a3c), lambda P, tl, C, t: P, 16); p.free = True
# Fransen unten, schwingen nach
for i in range(9):
    x = (i - 4) * 0.05
    e = np.array([x, -0.02 - 0.10 * math.sqrt(1 - (x / 0.24) ** 2), ZC - 0.66])
    def fr(P, tl, C, t, e=e):
        w = np.clip((e[2] - P[:, 2]) / 0.25, 0, 1)
        return turn(P, e, "y", 0.9 * np.clip(C("roll", tl - 0.14) - C("roll", tl), -0.4, 0.4) + 0.04 * math.sin(phase(C, t, 2) + x * 20), w)
    pipe(fig, "franse", e + np.stack([0 * q, 0 * q, -(0.20 + 0.06 * (i % 2)) * q], 1), 0.017, "filz", srgb((0xff6f6f, 0xffd34f, 0x5fc0ff)[i % 3]), fr, 8)
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.58, -0.22, 0.98]); an = arm_anim(n, p0, s, 0.3)
    pill(fig, "arm", p0, p0 + [s * 0.17, -0.10, -0.12], 0.05, 0.048, "vinyl", srgb(0x3a4aa8), an); ell(fig, "hand", p0 + [s * 0.21, -0.12, -0.15], 0.078, "vinyl", srgb(0xfff4e0), an, nu=30, nv=20)
U, F = sphere(12, 8)
N = 18
bits = Bits(fig, U, F, N, M["leucht"], [srgb(0xffd86a), srgb(0xffb04a)])
g = np.random.default_rng(5)
bx, by, bs, st = g.uniform(-1.05, 1.05, N), g.choice([-0.75, 0.45], N), g.uniform(0.014, 0.030, N), np.linspace(0.6, 2.2, N)
def fx(t, C):
    if C.mode == "idle":
        k = (t / T_I + np.arange(N) / 4) % 1; an = np.arange(N) < 4
    else:
        k = np.clip((t - st) / 1.35, 0, 1); an = np.ones(N, bool)
    bits.set(np.stack([bx + 0.07 * np.sin(k * 7 + bx * 6), by, 0.35 + 1.75 * k], 1), bs * np.sin(np.pi * k) ** 0.7 * an, 0 * k)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "laterne", 2.95, 1.25)
