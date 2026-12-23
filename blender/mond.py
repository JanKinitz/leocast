"""Mondi: Mondsichel mit Schlafmütze auf einer Wolke. Tippen: gähnt, kuschelt sich ein und schlummert, Sternchen gehen an."""
from kit import *
tap = {"open": [(0, 0), (0.25, 0.1), (0.60, 0.85), (1.0, 0.95), (1.25, 0.2), (1.4, 0.0), (3.2, 0)],
       "grin": [(0, 0), (0.6, -0.5), (1.0, -0.5), (1.4, 0), (3.2, 0)],
       "lid": [(0, 0), (0.2, 0.2), (0.6, 0.8), (1.05, 0.85), (1.3, 0.6), (1.6, 1), (2.6, 1), (2.85, 0), (3.2, 0)],
       "wide": [(0, 0), (3.2, 0)],
       "squash": [(0, 0), (0.3, -0.03), (0.75, 0.07), (1.05, 0.06), (1.5, -0.09), (1.85, -0.06), (2.2, -0.075), (2.6, -0.06), (3.0, 0), (3.2, 0)],
       "nod": [(0, 0), (0.7, -0.10), (1.05, -0.08), (1.6, 0.10), (2.6, 0.08), (3.05, 0), (3.2, 0)],
       "lean": [(0, 0), (0.8, -0.06), (1.6, 0.13), (2.1, 0.11), (2.6, 0.13), (3.05, 0), (3.2, 0)],
       "jump": [(0, 0), (0.8, 0.05), (1.5, -0.10), (2.6, -0.09), (3.05, 0), (3.2, 0)],
       "sterne": [(0, 0), (1.2, 0), (2.0, 1), (2.7, 1), (3.1, 0), (3.2, 0)]}
C, fig = start(tap, {"jump": [(0.03, 2, 0.2)], "lean": [(0.05, 1, 0)], "yaw": [(0.10, 1, 0)]}, T=3.2)
CX, ZC = -0.22, 1.16
th = np.linspace(-2.15, 1.62, 90)
path = np.stack([CX + 0.62 - 0.62 * np.cos(th), 0 * th, ZC + 0.72 * np.sin(th)], 1)
r = np.where(th < 0, 0.44 * np.cos(np.clip(th / 2.15, -1, 1) * math.pi / 2) ** 0.75, 0.44 * np.cos(np.clip(th / 1.9, -1, 1) * math.pi / 2) ** 0.75) + 0.015
V, F = tube(path, r, 90)
V[:, 1] *= 0.88
from mathutils import noise as mn
g = np.random.default_rng(4)
col = np.ones((len(V), 3)) * srgb(0xffe48a)
k = smooth(-0.1, 0.5, V[:, 0] - CX)[:, None]
col = col * (1 - 0.35 * k) + srgb(0xffc95e) * 0.35 * k
for x, z, q in ((-0.52, 1.42, .07), (-0.05, 1.62, .06), (-0.50, 0.92, .05), (0.02, 0.72, .075), (0.32, 0.52, .05)):
    d = np.hypot(V[:, 0] - x, V[:, 2] - z)
    m = (smooth(q * 1.1, q * 0.8, d) * (V[:, 1] < 0) * 0.55)[:, None]
    col = col * (1 - m) + srgb(0xeeb84e) * m
b = Part(fig, "mond", V, F, M["weich"], blush(V, col, [(CX - .30, 1.05), (CX + .27, 1.05)], 0.10, 0xff8f7a))
Gesicht(fig, b, 0.165, 1.24, 0.128, 0x4a6fd0, 0xffdf85, mz=0.975, mw=0.12, mh=0.17, cx=CX - 0.02, lidmat="weich", brow=0xc98f2e, off=0.012)
zipfelmuetze(fig, 1.80, 0.98, col=0x5a6fe0, cx=0.24)
# Wolke: bleibt liegen, gibt nur etwas nach
def wolke(P, tl, C, t):
    return P * [1, 1, 1 + 0.5 * float(C("jump", t)) - 0.0] + [0.02 * math.sin(phase(C, t, 1)), 0, 0]
for x, y, z, q in ((-0.72, 0.05, 0.25, .25), (-0.36, -0.22, 0.24, .30), (0.05, -0.28, 0.22, .29), (0.45, -0.20, 0.25, .31), (0.80, 0.05, 0.22, .23), (-0.2, 0.25, 0.32, .33), (0.3, 0.28, 0.33, .34)):
    p = ell(fig, "wolke", (x, y, z), (q, q, q * 0.88), "weich", lambda V: srgb(0xf6f8ff) * (1 - 0.35 * smooth(0.35, 0.0, V[:, 2])[:, None]) + srgb(0xaab8f0) * 0.35 * smooth(0.35, 0.0, V[:, 2])[:, None], wolke)
    p.free = True
SV, SF = star_shape(5, 0.5, 0.35)
N = 9
bits = Bits(fig, SV, SF, N, M["leucht"], [srgb(0xffe88a), srgb(0xfff6cf)])
pos = np.array([(-1.15, 1.9), (-0.85, 2.35), (-0.25, 2.45), (1.15, 1.75), (1.22, 1.15), (-1.2, 1.2), (0.95, 2.45), (-1.0, 0.8), (1.0, 0.75)])
def fx(t, C):
    tw = 0.75 + 0.25 * np.sin(phase(C, t, 2) + np.arange(N) * 2.1)
    if C.mode == "idle":
        s = (np.arange(N) < 3) * tw * 0.055
    else:
        a = np.array([float(C("sterne", max(0, t - 0.09 * i))) if t < 2.6 else float(C("sterne", t)) for i in range(N)])
        s = np.where(np.arange(N) < 3, 0.055, 0.0) * tw * (1 - a) + 0.085 * a * tw
    bits.set(np.stack([pos[:, 0], 0.4 + 0 * tw, pos[:, 1]], 1), s, 0.25 * np.sin(phase(C, t, 1) + np.arange(N)))
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "mond", 3.25, 1.39)
