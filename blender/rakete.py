"""Raketi: Tippen: Countdown-Zittern mit Rauch, hebt mit langem Feuerstrahl ab, dreht sich und landet weich."""
from kit import *
tap = {**FACE(c=0.62, l=1.62, a=1.88, b=2.65, T=3.1, n=4), **ARMS(1.3, c=0.62, l=1.62, a=1.88, n=4, st=0.2, T=3.1, wave="beide"),
       "dx": [(0, 0)] + [(0.06 + 0.04 * i, (0.004 + 0.0017 * i) * (-1) ** i) for i in range(14)] + [(0.66, 0), (3.1, 0)],
       "squash": [(0, 0), (0.60, -0.17), (0.74, 0.14), (1.1, 0.06), (1.5, 0.02), (1.65, -0.18), (1.82, 0.07), (1.98, -0.03), (2.15, 0), (3.1, 0)],
       "jump": [(0, 0), (0.64, 0), (0.86, 0.32), (1.10, 0.46), (1.32, 0.38), (1.62, 0), (3.1, 0)],
       "yaw": [(0, 0), (0.68, 0), (1.50, 6.283), (3.1, 6.283)], "lean": SWAY(1.9, 4, 0.2, 0.08, 3.1),
       "feuer": [(0, 0), (0.1, 0.25), (0.6, 0.6), (0.72, 2.0), (1.1, 1.8), (1.5, 1.0), (1.64, 0), (3.1, 0)]}
C, fig = start(tap, {"jump": [(0.03, 2, 0.2)]}, T=3.1)
WEISS, ROT, BLAU = srgb(0xf3f5fb), srgb(0xf03a3a), srgb(0x2f6fe0)
H = 0.30
V, F = lathe([0, 0.02, 0.10, 0.45, 0.85, 1.20, 1.45, 1.66, 1.78], [0.004, 0.30, 0.38, 0.52, 0.56, 0.49, 0.37, 0.19, 0.01], 120, 120)
V[:, 2] += H
z = V[:, 2] - H
col = np.where((z > 1.27)[:, None], ROT, WEISS)
col = np.where(((z > 1.22) & (z <= 1.27))[:, None], BLAU, col)
col = np.where((z < 0.20)[:, None], BLAU, col)
b = Part(fig, "rumpf", V, F, M["lack"], blush(V, col, [(-.31, 1.03), (.31, 1.03)], 0.11))
G = Gesicht(fig, b, 0.175, 1.25, 0.145, 0x2f7fd6, 0xe4e9f6, mz=0.985, mw=0.15, mh=0.15, lidmat="lack", brow=0x4a5a86, off=0.012)
# Bullauge mit Stern
c = G.front(0, 0.66, 0.0)
nrm = rot("x", 0.10)
al = np.linspace(0, 2 * math.pi, 61)
pipe(fig, "fenster", np.stack([0.135 * np.cos(al), 0 * al, 0.135 * np.sin(al)], 1) @ nrm.T + c, 0.032, "gold", srgb(0xffc531), caps=False)
ell(fig, "scheibe", c + [0, 0.02, 0], (0.125, 0.04, 0.125), "lack", srgb(0x16306e))
SV, SF = star_shape(5, 0.5, 0.35)
Part(fig, "stern", SV * 0.07 + c - [0, 0.035, 0], SF, M["leucht"], srgb(0xffe066))
for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):      # Nieten
    r = 0.523
    ell(fig, "niete", (np.cos(a) * r, np.sin(a) * r, H + 0.44), 0.02, "gold", srgb(0xc9d2ea), nu=12, nv=8)
# Flossen: weich gebogene Platten
for a in (0.0, math.pi, -math.pi / 2 + 0.0, math.pi / 2):
    if abs(a + math.pi / 2) < 0.01:
        continue
    U, F = sphere(40, 28)
    P = U * [0.24, 0.055, 0.32]
    P[:, 0] += 0.30 * np.clip(-(P[:, 2]) / 0.32, -0.6, 1) * 0.55
    P = (P + [0.52, 0, 0.42]) @ rot("z", a).T
    Part(fig, "flosse", P, F, M["lack"], ROT)
V, F = lathe([0.40, 0.32, 0.20, 0.17, 0.24], [0.20, 0.25, 0.30, 0.27, 0.05], 48, 30)
Part(fig, "duese", V, [f[::-1] for f in F], M["gold"], srgb(0x8f9ab8))
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.51, -0.10, 1.12])
    an = arm_anim(n, p0, s)
    pill(fig, "arm", p0, p0 + [s * 0.20, -0.10, -0.12], 0.06, 0.055, "lack", BLAU, an)
    ell(fig, "hand", p0 + [s * 0.27, -0.13, -0.16], 0.095, "vinyl", WEISS, an)
# Flamme: drei Schalen, die flackern
def flamme(k, L):
    def an(P, tl, C, t):
        f = float(C("feuer", t))
        q = np.clip((0.24 - P[:, 2]) / 0.24, 0, 1)
        n = 1 + 0.12 * math.sin(phase(C, t, 11) + k) + 0.07 * math.sin(phase(C, t, 17) + 2 * k)
        w = 0.10 * q * np.sin(9 * q - phase(C, t, 9) + k)
        r = 1 + 0.30 * min(f, 2)
        return np.stack([P[:, 0] * r + 0.5 * w, P[:, 1] * r, 0.24 - (0.24 - P[:, 2]) * (0.75 + 0.75 * f) * n], 1)
    return an
for k, (r, L, h) in enumerate(((0.19, 0.24, 0xff5a1f), (0.135, 0.20, 0xffa62e), (0.08, 0.15, 0xfff0a0))):
    V, F = lathe([0.26, 0.24, 0.24 - L * 0.4, 0.24 - L * 0.8, 0.24 - L], [0.01, r * 0.75, r, r * 0.45, 0.004], 32, 24)
    V[:, 1] -= 0.10 * k
    Part(fig, "flamme", V, [f[::-1] for f in F], M["leucht"], srgb(h), anim=flamme(k, L))
# Rauchwölkchen am Boden
U, F = sphere(22, 14)
N = 26
rauch = Bits(fig, U, F, N, M["weich"], [srgb(0xf2f4ff), srgb(0xd9def2)])
g = np.random.default_rng(6)
st = np.concatenate([np.linspace(0.05, 0.85, 17), np.linspace(1.50, 1.68, 9)]); an = g.uniform(0, 2 * math.pi, N); sp = g.uniform(0.5, 1.05, N)
def fx(t, C):
    k = np.clip((t - st) / 0.85, 0, 1) if C.mode == "tap" else np.zeros(N)
    d = 1 - (1 - k) ** 2
    P = np.stack([np.cos(an) * (0.18 + sp * d), np.sin(an) * (0.15 + 0.5 * sp * d), 0.09 + 0.22 * d * sp], 1)
    rauch.set(P, 0.16 * sp * np.sin(np.pi * np.clip(k, 0, 1)) ** 0.7, an)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "rakete", 3.1, 1.33)
