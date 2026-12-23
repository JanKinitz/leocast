"""Watschel: Pinguin. Tippen: watschelt, legt sich auf den Bauch, rutscht sanft übers Eis, steht auf und schüttelt den Schnee ab."""
from kit import *
tap = {"open": [(0, 0), (0.7, 0.1), (1.1, 0.5), (1.8, 0.4), (2.2, 0.1), (3.6, 0)], "grin": [(0, 0), (1.0, 0.3), (3.0, 0.3), (3.6, 0)],
       "joy": [(0, 0), (2.60, 0), (2.78, 1), (3.15, 1), (3.32, 0), (3.6, 0)], "lid": [(0, 0), (2.3, 0), (2.4, 0.6), (2.55, 0), (3.6, 0)], "wide": [(0, 0), (0.75, 0), (1.05, 0.6), (1.9, 0), (3.6, 0)],
       "yaw": [(0, 0), (0.15, 0.15), (0.40, -0.15), (0.75, 0.95), (2.05, 0.95), (2.45, 0), (3.6, 0)],
       "roll": [(0, 0), (0.18, -0.13), (0.40, 0.13), (0.62, -0.05), (0.78, 0.05), (1.10, 1.32), (1.95, 1.32), (2.38, -0.05), (2.52, 0.0), (2.62, 0.09), (2.72, -0.09), (2.82, 0.07), (2.92, -0.05), (3.05, 0), (3.6, 0)],
       "jump": [(0, 0), (0.70, 0), (0.88, 0.08), (1.12, -0.33), (1.92, -0.33), (2.2, -0.05), (2.42, 0), (3.6, 0)],
       "dx": [(0, 0), (0.4, -0.05), (0.75, -0.24), (1.10, -0.40), (1.35, -0.08), (1.9, 0.15), (2.0, 0.16), (2.45, 0.0), (3.6, 0)],
       "squash": [(0, 0), (0.72, -0.08), (0.9, 0.04), (1.15, 0), (2.4, 0.03), (2.52, -0.08), (2.7, 0.02), (2.9, 0), (3.6, 0)], "nod": [(0, 0), (3.6, 0)], "lean": [(0, 0), (3.6, 0)],
       "armL": [(0, 0), (0.18, 0.6), (0.4, 0.3), (0.75, 0.8), (1.1, 1.0), (1.9, 0.9), (2.4, 0.3), (2.62, 0.9), (2.74, 0.4), (2.86, 0.8), (3.1, 0.2), (3.6, 0)],
       "armR": [(0, 0), (0.18, 0.3), (0.4, 0.6), (0.75, 0.8), (1.1, 1.0), (1.9, 0.9), (2.4, 0.3), (2.62, 0.9), (2.74, 0.4), (2.86, 0.8), (3.1, 0.2), (3.6, 0)]}
C, fig = start(tap, {"roll": [(0.035, 2, 0.1)]}, T=3.6, rollh=0.90)
BL, W, OR = srgb(0x35508f), srgb(0xfffdf8), srgb(0xff9f2e)
V, F = lathe([0.06, 0.09, 0.30, 0.65, 1.00, 1.35, 1.66, 1.80], [0.004, 0.33, 0.53, 0.57, 0.50, 0.46, 0.28, 0.004], 120, 110, 0.90)
def weiss(R):
    x, z = R[:, 0], R[:, 2]
    herz = np.minimum(np.hypot((x - 0.17) / 0.235, (z - 1.36) / 0.235), np.hypot((x + 0.17) / 0.235, (z - 1.36) / 0.235))
    unten = np.hypot(x / 0.33, (z - 1.16) / 0.22)
    bauch = np.hypot(x / 0.41, (z - 0.60) / 0.46)
    return smooth(1.05, 0.95, np.minimum(np.minimum(herz, unten), bauch)) * (R[:, 1] < 0)
b = Part(fig, "koerper", V, F, M["haut"], BL * 0.6 * (1 - weiss(V)[:, None]) + W * weiss(V)[:, None])
G = Gesicht(fig, b, 0.17, 1.37, 0.128, 0x2b2f4a, 0xe9edfa, mz=1.075, mw=0.12, mh=0.12, off=0.045, brow=None)
def col(R):
    m = weiss(R)[:, None]
    return blush(R, BL * (1 - m) + W * m, [(-.31, 1.19), (.31, 1.19)], 0.095)
flausch(fig, b, 48000, lambda R: Gesicht.frei(R, 0.05 + 0.10 * smooth(1.70, 1.79, R[:, 2]), 0.17, 1.37, 0.128) * smooth(0.06, 0.12, R[:, 2]), col, mat="sonnig", nclump=3000, comb=(0, 0, -0.45), npt=4, mask=G.mask(0.03))
sp = G.front(0, 1.235, 0.02)
V, F = lathe([-0.02, 0.03, 0.12, 0.20], [0.105, 0.095, 0.05, 0.006], 36, 24)
V = V * [1, 0.62, 1] @ rot("x", math.pi / 2 + 0.15).T + sp
Part(fig, "schnabel", V, F, M["lack"], OR)
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.47, -0.02, 1.02])
    an = arm_anim(n, p0, s)
    U, F = sphere(44, 32)
    P = (U * [0.075, 0.19, 0.32] + [0, 0, -0.26]) @ rot("y", -s * 0.28).T + p0
    f_ = Part(fig, "fluegel", P, F, M["haut"], BL * 0.6, anim=an)
    flausch(fig, f_, 8500, 0.045, BL * 0.9, mat="sonnig", nclump=600, comb=(0, 0, -0.5))
    for i in (-1, 0, 1):
        pill(fig, "zeh", (s * 0.22, -0.14, 0.055), (s * 0.23 + 0.10 * i, -0.46 + 0.03 * abs(i), 0.045), 0.06, 0.05, "lack", OR, nu=18)
# Ringelschal
al = np.linspace(0, 2 * math.pi, 120)
V, F = tube(np.stack([0.485 * np.cos(al), 0.435 * np.sin(al), 0.99 + 0.025 * np.sin(al)], 1), 0.075, 24, False)
Part(fig, "schal", V, F, M["filz"], np.where((np.sin(np.repeat(al, 24) * 12) > 0)[:, None], srgb(0xe8455a), srgb(0xffe9d0)))
def weh(P, tl, C, t):
    w = np.clip((0.98 - P[:, 2]) / 0.4, 0, 1)
    return turn(P, np.array([0.24, -0.45, 0.98]), "y", 0.5 * np.clip(C("roll", tl - 0.12) - C("roll", tl), -0.6, 0.6) + 0.05 * math.sin(phase(C, t, 2)), w)
V, F = capsule((0.24, -0.47, 0.96), (0.30, -0.54, 0.60), 0.085, 0.09, 40, 24); V[:, 1] = -0.52 + (V[:, 1] + 0.52) * 0.45 - 0.03
Part(fig, "schalende", V, F, M["filz"], np.where((np.sin(V[:, 2] * 38) > 0)[:, None], srgb(0xe8455a), srgb(0xffe9d0)), anim=weh)
# Schneespritzer beim Rutschen und Schütteln
U, F = sphere(12, 8)
N = 34
bits = Bits(fig, U, F, N, M["weich"], [srgb(0xffffff), srgb(0xdfeaff)])
g = np.random.default_rng(3)
st = np.concatenate([np.linspace(1.12, 1.75, 20), np.full(14, 2.62) + g.uniform(0, 0.25, 14)])
vx = np.concatenate([g.uniform(-0.8, -0.15, 20), g.uniform(-1, 1, 14)]); vz = np.concatenate([g.uniform(0.35, 0.95, 20), g.uniform(0.3, 0.9, 14)]); by = g.uniform(-0.6, 0.1, N)
def fx(t, C):
    k = np.clip((t - st) / 0.75, 0, 1) if C.mode == "tap" else np.zeros(N)
    x0 = np.array([float(C("dx", s_)) for s_ in st]) * 1.0 if C.mode == "tap" else np.zeros(N)
    z0 = np.concatenate([np.full(20, 0.08), np.full(14, 1.0)])
    bits.set(np.stack([x0 + vx * k, by, np.maximum(z0 + vz * k - 1.25 * k ** 2, 0.03)], 1), 0.042 * np.sin(np.pi * k) ** 0.6, 0 * k)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "pinguin", 2.85, 1.10)
