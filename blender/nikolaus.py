"""Nikolaus: Tippen: dreimal „Ho!“ mit wackelndem Bauch, dann springen Päckchen aus dem Sack und er winkt."""
from kit import *
ho = [0.16, 0.56, 0.96]
tap = {"open": [(0, 0)] + [p for h in ho for p in ((h - 0.05, 0.1), (h + 0.05, 1.0), (h + 0.20, 0.8), (h + 0.30, 0.15))] + [(1.5, 0.9), (1.75, 0.6), (2.0, 0.9), (2.25, 0.6), (2.5, 0.05), (2.9, 0)],
       "grin": [(0, 0), (0.2, -0.3), (1.2, -0.3), (1.5, 0.4), (2.4, 0.3), (2.9, 0)],
       "joy": [(0, 0), (0.12, 0), (0.24, 1), (1.24, 1), (1.36, 0), (1.62, 0), (1.76, 1), (2.45, 1), (2.6, 0), (2.9, 0)],
       "wide": [(0, 0), (1.3, 0), (1.42, 1), (1.6, 0.6), (1.75, 0), (2.9, 0)], "lid": [(0, 0), (2.9, 0)],
       "squash": [(0, 0)] + [p for h in ho for p in ((h - 0.04, -0.07), (h + 0.07, 0.07), (h + 0.18, -0.04), (h + 0.28, 0.02))] + [(1.34, -0.2), (1.46, 0.10), (1.75, 0), (1.88, -0.18), (2.02, 0.05), (2.2, 0), (2.9, 0)],
       "jump": [(0, 0), (1.36, 0), (1.5, 0.10), (1.62, 0.13), (1.74, 0.09), (1.87, 0), (2.9, 0)],
       "nod": [(0, 0)] + [p for h in ho for p in ((h - 0.04, 0.05), (h + 0.08, -0.13))] + [(1.34, 0.12), (1.55, -0.08), (2.9, 0)],
       "lean": SWAY(1.95, 2, 0.22, 0.08, 2.9),
       "armL": [(0, 0), (0.15, -0.35), (1.2, -0.35), (1.34, -0.4), (1.55, 1.2), (1.8, 0.8), (2.1, 0.2), (2.9, 0)],
       "armR": [(0, 0), (0.15, -0.35), (1.2, -0.35), (1.34, -0.4), (1.55, 1.5), (1.74, 1.0), (1.93, 1.55), (2.12, 1.0), (2.31, 1.5), (2.6, 0.2), (2.9, 0)]}
C, fig = start(tap, T=2.9)
ROT, HAUT = srgb(0xd81f30), srgb(0xffc9a3)
b = ell(fig, "mantel", (0, 0, 0.64), (0.68, 0.60, 0.58), "filz", ROT, nu=90, nv=60)
bb = fig.bvh(b)
def vorn(x, z, off=0.0):
    return np.array([x, bb.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0].y - off, z])
z = np.linspace(1.10, 0.16, 40)
p = pipe(fig, "leiste", np.stack([vorn(0, k, -0.01) for k in z]), 0.06, "filz", srgb(0xf4f1ea))
flausch(fig, p, 5000, 0.055)
flausch(fig, ring(fig, "saum", (0, 0, 0.17), 0.45, 0.40, 0.075, "filz", srgb(0xf4f1ea)), 9000, 0.065, nclump=700)
zg = 0.60
al = np.linspace(0, 2 * math.pi, 73)
V, F = tube(np.stack([0.675 * np.cos(al), 0.595 * np.sin(al), zg + 0 * al], 1), 0.05, 12, False)
V[:, 2] = zg + (V[:, 2] - zg) * 1.7
Part(fig, "guertel", V, F, M["lack"], srgb(0x241a1c))
c = vorn(0, zg, 0.05)
s_ = np.linspace(0, 2 * math.pi, 81)
sq = lambda u: np.sign(u) * np.abs(u) ** 0.35
pipe(fig, "schnalle", np.stack([0.13 * sq(np.cos(s_)), c[1] + 0 * s_, zg + 0.11 * sq(np.sin(s_))], 1), 0.028, "gold", srgb(0xffc531), caps=False)
for s, n in ((-1, "armL"), (1, "armR")):
    ell(fig, "stiefel", (s * 0.28, -0.20, 0.11), (0.20, 0.29, 0.13), "lack", srgb(0x2a1d20))
    p0 = np.array([s * 0.56, -0.10, 0.90]); p1 = np.array([s * 0.86, -0.26, 0.66])
    an = arm_anim(n, p0, s)
    pill(fig, "arm", p0, p1, 0.145, 0.125, "filz", ROT, an)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    m = pill(fig, "stulpe", p1 + d * 0.05, p1 + d * 0.07, 0.135, 0.135, "filz", srgb(0xf4f1ea), an)
    flausch(fig, m, 4000, 0.05)
    ell(fig, "handschuh", p1 + d * 0.21, 0.115, "filz", srgb(0x2e7d46), an)
    ell(fig, "daumen", p1 + d * 0.17 + [-s * 0.08, -0.03, 0.09], (0.045, 0.045, 0.07), "filz", srgb(0x2e7d46), an)
U, F = sphere(100, 70)
V = U * [0.46, 0.43, 0.43] + [0, 0, 1.42]
k = ell(fig, "kopf", (0, 0, 1.42), (0.46, 0.43, 0.43), "haut", lambda V: blush(V, HAUT, [(-.30, 1.36), (.30, 1.36)], 0.13, 0xff6f70), nu=100, nv=70)
G = Gesicht(fig, k, 0.155, 1.49, 0.118, 0x3f7fc0, 0xffbf96, brow=None)
bart = ell(fig, "bart", (0, -0.20, 1.20), (0.40, 0.27, 0.25), "haut", srgb(0xd8d4cc), nu=70, nv=50)
G2 = Gesicht.__new__(Gesicht); G2.bvh = fig.bvh(bart)
G2.mouth = Mouth(fig, G2.bvh, 0, 1.225, 0.12, 0.13, M["mund"], off=0.075, curve=0.3)
flausch(fig, bart, 24000, lambda R: 0.10 + 0.22 * smooth(1.22, 1.0, R[:, 2]) * smooth(0.0, -0.25, R[:, 1]), srgb(0xfbf8f2), comb=lambda R: np.stack([R[:, 0] * 0.5, -0.25 + 0 * R[:, 0], -0.8 + 0 * R[:, 0]], 1), clump=0.6, nclump=420, npt=6, swing=0.04, mask=G2.mask(0.04))
for s in (-1, 1):
    m = pill(fig, "schnurrbart", (s * 0.05, -0.50, 1.315), (s * 0.23, -0.44, 1.275), 0.05, 0.028, "haut", srgb(0xe6e2da))
    flausch(fig, m, 3500, 0.075, srgb(0xffffff), comb=(s * 0.8, 0, -0.25), clump=0.5, nclump=110, npt=5)
    c = G.front(s * 0.165, 1.655, 0.015)
    m = pill(fig, "braue", c - [0.055, 0, s * 0.008], c + [0.055, 0, s * -0.008], 0.022, 0.022, "haut", srgb(0xf4f1ea), lambda P, tl, C, t: P + np.array([0, 0, 0.03]) * C("wide", tl)[:, None])
    flausch(fig, m, 1200, 0.035, clump=0.4, nclump=60)
ell(fig, "nase", G.front(0, 1.385, 0.035), (0.075, 0.07, 0.066), "vinyl", srgb(0xff8f80))
zipfelmuetze(fig, 1.735, 1.12, cx=0.0)
# Sack hinter ihm
def sackform(V):
    return srgb(0xa9713d)
ell(fig, "sack", (-0.62, 0.42, 0.62), (0.44, 0.38, 0.52), "filz", sackform)
ring(fig, "schnur", (-0.62, 0.42, 1.10), 0.17, 0.16, 0.035, "filz", srgb(0xffd45c))
ell(fig, "sackzipfel", (-0.62, 0.42, 1.18), (0.22, 0.19, 0.10), "filz", srgb(0xb98048))
# Päckchen
U, F = sphere(20, 14)
V = U / (np.abs(U) ** 8).sum(1)[:, None] ** (1 / 8)
band = (np.abs(V[:, 0]) < 0.22) | (np.abs(V[:, 1]) < 0.22)
N = 6
bits = Bits(fig, V, F, N, M["lack"], [srgb(0x2f9e5b)])
farben = [0x2f9e5b, 0x3f7fe0, 0xffc531, 0xd84fa0, 0x2fb5c4, 0xff7a2f]
bits.p.set_col(np.concatenate([np.where(band[:, None], srgb(0xfff4dc), srgb(h)) for h in farben]))
vx = np.array([-0.55, -0.1, 0.45, 0.95, 0.2, -0.9]); st = 1.40 + 0.07 * np.arange(N)
def fx(t, C):
    k = np.clip((t - st) / 1.0, 0, 1) if C.mode == "tap" else np.zeros(N)
    P = np.stack([-0.62 + (vx + 0.62) * k * 1.15, 0.45 - 0.25 * k, 1.15 + 3.7 * k - 3.6 * k ** 2 - 0.0 * k], 1)
    bits.set(P, 0.095 * smooth(0, 0.1, k) * smooth(1.0, 0.78, k), k * 5 + vx, k * 4)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "nikolaus", 3.25, 1.38)
