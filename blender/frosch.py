"""Quaki: Froschkönig. Tippen: quakt zweimal mit dicker Schallblase, springt hoch, landet platsch und lacht."""
from kit import *
tap = {"open": [(0, 0), (0.14, 0.1), (0.24, 0.8), (0.42, 0.25), (0.52, 0.1), (0.62, 0.9), (0.82, 0.25), (0.95, 0.1), (1.12, 1.0), (1.45, 0.9), (1.6, 0.3)] + [(1.8 + 0.1 * i, 0.95 if i % 2 == 0 else 0.6) for i in range(8)] + [(2.72, 0.05), (3.0, 0)],
       "grin": [(0, 0), (0.24, -0.25), (0.82, -0.25), (1.1, 0.1), (1.8, 0.2), (2.5, 0.2), (3.0, 0)],
       "joy": [(0, 0), (1.68, 0), (1.82, 1), (2.5, 1), (2.66, 0), (3.0, 0)],
       "lid": [(0, 0), (0.12, 0.35), (0.40, 0.4), (0.52, 0.2), (0.64, 0.4), (0.84, 0.4), (1.0, 0.3), (1.08, 0), (1.55, 0), (1.62, 0.6), (1.72, 0), (3.0, 0)],
       "wide": [(0, 0), (1.0, 0), (1.16, 1.1), (1.5, 0.8), (1.66, 0), (3.0, 0)],
       "sack": [(0, 0), (0.12, 0), (0.24, 1.0), (0.34, 0.95), (0.48, 0), (0.54, 0), (0.66, 1.15), (0.78, 1.05), (0.92, 0), (3.0, 0)],
       "squash": [(0, 0), (0.14, -0.05), (0.26, 0.06), (0.46, -0.05), (0.66, 0.07), (0.85, -0.06), (0.99, -0.28), (1.12, 0.18), (1.35, 0.05), (1.55, 0.06), (1.64, -0.30), (1.80, 0.10), (1.94, -0.04), (2.1, 0), (3.0, 0)],
       "jump": [(0, 0), (1.01, 0), (1.15, 0.38), (1.31, 0.55), (1.46, 0.38), (1.60, 0), (3.0, 0)],
       "bein": [(0, 0), (1.0, 0), (1.14, 1), (1.4, 0.8), (1.6, 0), (3.0, 0)],
       "nod": [(0, 0), (0.24, -0.08), (0.5, 0.03), (0.66, -0.08), (0.98, 0.15), (1.2, -0.12), (1.64, 0.12), (1.9, 0), (3.0, 0)],
       "lean": SWAY(1.85, 3, 0.22, 0.09, 3.0),
       "armL": [(0, 0), (0.98, -0.3), (1.16, 1.5), (1.45, 1.2), (1.64, 0), (1.85, 0.6), (2.4, 0.4), (3.0, 0)],
       "armR": [(0, 0), (0.98, -0.3), (1.16, 1.5), (1.45, 1.2), (1.64, 0), (1.85, 0.6), (2.4, 0.4), (3.0, 0)]}
C, fig = start(tap, {"sack": [(0.10, 2, 0)]}, T=3.0)
GR, DU, HE = srgb(0x5cc436), srgb(0x2f8f2f), srgb(0xeaf7a8)
def haut(V):
    bauch = smooth(1.05, 0.85, np.hypot(V[:, 0] / 0.46, (V[:, 2] - 0.42) / 0.33)) * (V[:, 1] < 0)
    fl = np.sin(V[:, 0] * 7 + 1) * np.sin(V[:, 1] * 6 + 1) * np.sin(V[:, 2] * 8)
    k = (smooth(0.4, 0.5, fl) * 0.6 * (V[:, 1] > -0.35))[:, None]
    c = GR * (1 - k) + DU * k
    c = c * (1 - bauch[:, None]) + HE * bauch[:, None]
    return blush(V, c, [(-.50, .80), (.50, .80)], 0.12)
b = ell(fig, "koerper", (0, 0, 0.66), (0.72, 0.60, 0.54), "lack", haut, nu=130, nv=90)
g0 = fig.bvh(b)
class _G: pass
for s in (-1, 1):
    a_ = ell(fig, "augenhuegel", (s * 0.33, -0.12, 1.17), (0.25, 0.24, 0.25), "lack", GR, nu=60, nv=40)
    Eye(fig, np.array([s * 0.335, -0.25, 1.20]), 0.20, 0xd99a10, 0x6fd048, s, M["lack"], M["auge"], yaw=0.10)
mouth = Mouth(fig, g0, 0, 0.72, 0.30, 0.20, M["mund"], off=0.012, curve=0.30, line=0.03)
for s in (-1, 1):
    y = g0.ray_cast(Vector((s * 0.07, -5, 0.93)), Vector((0, 1, 0)))[0].y
    ell(fig, "nuester", (s * 0.07, y, 0.93), (0.018, 0.012, 0.022), "vinyl", srgb(0x1f6a24), nu=14, nv=10)
def blase(P, tl, C, t):
    f = max(0.0, float(C("sack", t)))
    c = np.array([0, -0.46, 0.44])
    return (P - c) * [0.55 + 0.75 * f, 0.4 + 1.2 * f, 0.5 + 0.7 * f] + c - [0, 0.10 * f, 0.02 * f]
ell(fig, "blase", (0, -0.46, 0.44), (0.28, 0.17, 0.20), "vinyl", srgb(0xf6fcc4), blase)
for s, n in ((-1, "armL"), (1, "armR")):
    def bein(P, tl, C, t, s=s):
        f = C("bein", tl)
        w = smooth(0.45, 0.05, P[:, 2])
        return P + np.stack([-s * 0.10 * f * w, 0 * f, -0.30 * f * w], 1)
    ell(fig, "schenkel", (s * 0.58, 0.02, 0.30), (0.24, 0.32, 0.25), "lack", GR, bein, R=rot("y", s * 0.3))
    for i in (-1, 0, 1):
        p1 = np.array([s * (0.58 + 0.13 * i) , -0.52 + 0.04 * abs(i), 0.05])
        pill(fig, "zeh", (s * 0.56, -0.24, 0.07), p1, 0.065, 0.045, "lack", GR, bein, 18)
        ell(fig, "ballen", p1, (0.068, 0.068, 0.045), "vinyl", srgb(0xffb02e), bein, 24, 16)
    p0 = np.array([s * 0.50, -0.36, 0.58])
    an = arm_anim(n, p0, s, 0.35)
    p1 = p0 + [s * 0.14, -0.16, -0.24]
    pill(fig, "arm", p0, p1, 0.075, 0.055, "lack", GR, an)
    for i in (-1, 0, 1):
        e = p1 + [s * 0.02 + 0.075 * i, -0.07, -0.06 + 0.03 * abs(i)]
        pill(fig, "finger", p1, e, 0.035, 0.03, "lack", GR, an, 14)
        ell(fig, "ballen", e, 0.042, "vinyl", srgb(0xffb02e), an, 20, 14)
# Krönchen
def krone(P, tl, C, t):
    P = P + np.stack([0 * tl, 0 * tl, np.clip(0.8 * (C("jump", tl - 0.09) - C("jump", tl)), -0.02, 0.14) ], 1)
    return turn(P, np.array([0, 0, 1.2]), "y", 0.12 + np.clip(1.5 * (C("lean", tl - 0.12) - C("lean", tl)), -0.2, 0.2))
a = np.linspace(0, 2 * math.pi, 150, endpoint=False)
zk = np.abs(((a / (2 * math.pi) * 5) % 1) - 0.5) * 2
rows = [np.stack([np.cos(a) * r * (1 + 0.12 * q), np.sin(a) * r * (1 + 0.12 * q), 1.17 + q * (0.09 + 0.13 * zk ** 1.2)], 1) for q, r in [(v, 0.17) for v in np.linspace(0, 1, 16)] + [(v, 0.145) for v in np.linspace(1, 0, 16)]]
Part(fig, "krone", np.concatenate(rows), grid_faces(150, 32, True), M["gold"], srgb(0xffc531), anim=krone)
for i in range(5):
    w = 2 * math.pi * i / 5
    ell(fig, "perle", (np.cos(w) * 0.18, np.sin(w) * 0.18, 1.40), 0.03, "gold", srgb(0xffd860), krone, 16, 12)
    w += math.pi / 5 + 0.0
    ell(fig, "stein", (np.cos(w) * 0.175, np.sin(w) * 0.175, 1.215), 0.026, "lack", srgb((0xe8344a, 0x3f7fe0)[i % 2]), krone, 16, 12)
if __name__ == "__main__":
    los(fig, C, "frosch", 2.75, 1.12)
