"""Hoppel: Tippen: drei Hopser nach links, rechts und zur Mitte, die Ohren schlackern, dann wackelt er lachend."""
from kit import *
h = [(0.16, 0.50, 0.22), (0.62, 0.96, 0.22), (1.08, 1.50, 0.24)]
tap = {**FACE(c=0.16, l=1.50, a=1.78, b=2.5, n=4, T=2.9),
       "jump": [(0, 0)] + [p for a, b, j in h for p in ((a, 0), ((a + b) / 2, j), (b, 0))] + [(2.9, 0)],
       "squash": [(0, 0)] + [p for a, b, j in h for p in ((a - 0.02, -0.18), (a + 0.09, 0.10), (b - 0.06, 0.04), (b + 0.035, -0.17))] + [(1.68, 0.07), (1.84, -0.02), (2.0, 0), (2.9, 0)],
       "dx": [(0, 0), (0.16, 0), (0.50, -0.26), (0.62, -0.26), (0.96, 0.26), (1.08, 0.26), (1.50, 0), (2.9, 0)],
       "yaw": [(0, 0), (0.16, -0.35), (0.5, -0.35), (0.62, 0.35), (0.96, 0.35), (1.08, 0.2), (1.50, 0), (2.9, 0)],
       "lean": SWAY(1.78, 4, 0.18, 0.10, 2.9), **ARMS(0.9, c=0.16, l=1.5, a=1.78, n=4, st=0.18, T=2.9),
       "ohr": [(0, 0), (0.18, 0.1), (0.34, -0.35), (0.52, 0.35), (0.78, -0.35), (0.98, 0.35), (1.28, -0.45), (1.53, 0.5), (1.72, -0.2), (1.9, 0.12), (2.05, -0.08), (2.3, 0), (2.9, 0)]}
C, fig = start(tap, {"ohr": [(0.08, 2, 0.1)]}, T=2.9)
W, CR, ROSA = srgb(0xfff6ec), srgb(0xe8cdb4), srgb(0xffa0b4)
def lang(R):
    L = 0.085 + 0 * R[:, 0]
    L = L * (0.32 + 0.68 * smooth(0.8, 1.25, np.hypot(R[:, 0] / 0.27, (R[:, 2] - 1.10) / 0.21)))
    return Gesicht.frei(R, L, 0.185, 1.36, 0.145)
b = ell(fig, "bauch", (0, 0, 0.56), (0.52, 0.46, 0.50), "haut", CR, nu=70, nv=46)
flausch(fig, b, 24000, 0.10, lambda R: np.where((np.hypot(R[:, 0] / 0.30, (R[:, 2] - 0.55) / 0.33) < 1)[:, None] & (R[:, 1:2] < 0), srgb(0xffffff), srgb(0xf3dcc4)), clump=0.5, nclump=900, comb=(0, 0, -0.5), npt=5)
k = ell(fig, "kopf", (0, -0.03, 1.27), (0.50, 0.44, 0.43), "haut", CR, nu=100, nv=70)
G = Gesicht(fig, k, 0.185, 1.36, 0.145, 0x7a4a20, 0xf5dfc8, mz=1.045, mw=0.125, mh=0.15, off=0.05, teeth=1, brow=0xc49a72, boff=0.06)
flausch(fig, k, 34000, lang, lambda R: blush(R, np.where((np.hypot(R[:, 0] / 0.27, (R[:, 2] - 1.14) / 0.17) < 1)[:, None], srgb(0xffffff), srgb(0xf6e2cc)), [(-.35, 1.19), (.35, 1.19)], 0.11, 0xff8fa5), clump=0.5, nclump=1500, comb=lambda R: np.stack([R[:, 0] * 0.5, 0 * R[:, 0], -0.3 + 0 * R[:, 0]], 1), npt=5, mask=G.mask(0.035))
for s, n in ((-1, "armL"), (1, "armR")):
    m = ell(fig, "schnute", G.front(s * 0.07, 1.165, -0.01), (0.092, 0.075, 0.058), "haut", W)
    flausch(fig, m, 6000, 0.022, srgb(0xffffff), nclump=2500)
    for i in (-1, 0, 1):      # Schnurrhaare
        q = np.linspace(0, 1, 10)
        c = G.front(s * 0.14, 1.165 + 0.025 * i, 0.06)
        pipe(fig, "schnurrhaar", c + np.stack([s * 0.24 * q, 0 * q, 0.05 * i * q - 0.02 * q ** 2], 1), 0.004, "haut", srgb(0xffffff), nu=6)
    # Ohren: rechts mit Knick
    p0 = np.array([s * 0.19, 0.02, 1.62])
    q = np.linspace(0, 1, 40)
    kn = 0.16 * smooth(0.55, 1, q) if s > 0 else 0 * q
    path = p0 + np.stack([s * (0.13 * q + kn), 0 * q - 0.0, 0.66 * q - 1.3 * kn * q], 1)
    def ohr(P, tl, C, t, p0=p0, s=s):
        w = np.clip((P[:, 2] - p0[2]) / 0.6, 0, 1)
        P = turn(P, p0, "y", -s * C("ohr", tl - 0.06 * w), 0.35 + 0.65 * w)
        return turn(P, p0, "x", 0.5 * C("ohr", tl - 0.05), w)
    V, F = tube(path, 0.115 * np.sin(np.pi * (0.16 + 0.80 * q)) ** 0.8 + 0.01, 28)
    V[:, 1] = V[:, 1] * 0.5
    o = Part(fig, "ohr", V, F, M["haut"], CR, anim=ohr)
    flausch(fig, o, 11000, lambda R, path=path: 0.055 * np.where((R[:, 1] < -0.012) & (cKDTree(path).query(R * [1, 0, 1])[0] < 0.062), 0.15, 1), lambda R, path=path: np.where(((R[:, 1] < -0.012) & (cKDTree(path).query(R * [1, 0, 1])[0] < 0.062))[:, None], ROSA, srgb(0xf6e2cc)), nclump=500, comb=(0, 0, 0.4), npt=4)
    p0 = np.array([s * 0.42, -0.16, 0.78]); p1 = np.array([s * 0.58, -0.36, 0.66])
    an = arm_anim(n, p0, s)
    a_ = pill(fig, "arm", p0, p1, 0.095, 0.105, "haut", CR, an)
    flausch(fig, a_, 6500, 0.07, srgb(0xf6e2cc), nclump=220, comb=(0, 0, -0.4))
    f = ell(fig, "fuss", (s * 0.28, -0.26, 0.11), (0.17, 0.32, 0.11), "haut", W)
    flausch(fig, f, 8000, lambda R: 0.055 * smooth(0, 0.06, R[:, 2]), srgb(0xffffff), nclump=300, comb=(0, -0.3, -0.2))
    if s > 0:                 # Möhre in der Pfote
        q = np.linspace(0, 1, 40)
        c = p1 + [0.02, -0.12, -0.10]
        pipe(fig, "moehre", c + np.stack([0.10 * q, -0.02 * q, 0.34 * q], 1), 0.075 * np.clip(q * 1.5 + 0.12, 0, 1) ** 0.7 * (1 + 0.05 * np.sin(q * 34)) * np.clip((1.04 - q) * 12, 0, 1) ** 0.5, "vinyl", srgb(0xff7a1a), an, 20)
        for j in (-1, 0, 1):
            pipe(fig, "kraut", c + [0.10, -0.02, 0.33] + np.stack([0.03 * q + 0.08 * j * q, 0 * q, 0.17 * q], 1), 0.018 * np.sin(np.pi * (0.1 + 0.85 * q)), "vinyl", srgb(0x4faf3a), an, 10)
ell(fig, "nase", G.front(0, 1.232, 0.05), (0.052, 0.04, 0.038), "vinyl", srgb(0xff7f95))
if __name__ == "__main__":
    los(fig, C, "hase", 3.12, 1.31)
