"""Uhu: Tippen: ruft „Huhu“, dreht den Kopf einmal ganz herum, staunt, flattert hoch und lacht."""
from kit import *
tap = {"open": [(0, 0), (0.10, 0.6), (0.28, 0.1), (0.36, 0.7), (0.62, 0.05), (1.40, 0.1), (1.55, 1.0), (1.95, 0.8), (2.08, 0.4)] + [(2.2 + 0.1 * i, 0.9 if i % 2 == 0 else 0.55) for i in range(6)] + [(2.95, 0.05), (3.2, 0)],
       "grin": [(0, 0), (3.2, 0)], "joy": [(0, 0), (2.08, 0), (2.2, 1), (2.75, 1), (2.9, 0), (3.2, 0)],
       "lid": [(0, 0), (0.10, 0.45), (0.55, 0.45), (0.66, 0), (1.30, 0), (1.36, 1), (1.45, 0), (1.52, 0), (3.2, 0)],
       "wide": [(0, 0), (0.6, 0), (0.8, 0.8), (1.25, 0.5), (1.5, 1.2), (1.9, 0.8), (2.08, 0), (3.2, 0)],
       "kopf": [(0, 0), (0.62, 0), (0.72, -0.25), (1.18, 6.45), (1.28, 6.22), (1.38, 6.283), (3.2, 6.283)],
       "squash": [(0, 0), (0.10, -0.05), (0.22, 0.03), (0.36, -0.06), (0.60, 0.02), (1.38, 0), (1.50, -0.18), (1.62, 0.10), (1.85, 0.03), (2.02, 0.04), (2.10, -0.16), (2.24, 0.06), (2.4, 0), (3.2, 0)],
       "jump": [(0, 0), (1.52, 0), (1.66, 0.20), (1.80, 0.27), (1.94, 0.18), (2.06, 0), (3.2, 0)],
       "nod": [(0, 0), (0.10, 0.10), (0.26, 0), (0.38, 0.12), (0.62, 0), (3.2, 0)], "lean": SWAY(2.2, 3, 0.2, 0.08, 3.2),
       "armL": [(0, 0), (0.6, 0.1), (1.42, -0.1), (1.56, 1.7), (1.67, 0.6), (1.78, 1.7), (1.89, 0.6), (2.0, 1.5), (2.15, 0.1), (2.3, 0.5), (2.7, 0.3), (3.2, 0)],
       "armR": [(0, 0), (0.6, 0.1), (1.42, -0.1), (1.56, 1.7), (1.67, 0.6), (1.78, 1.7), (1.89, 0.6), (2.0, 1.5), (2.15, 0.1), (2.3, 0.5), (2.7, 0.3), (3.2, 0)]}
C, fig = start(tap, {"kopf": [(0.18, 1, 0.1)], "yaw": [(0.06, 1, 0)]}, T=3.2)
BR, HE, CR, OR = srgb(0x9a5a2c), srgb(0xd08a48), srgb(0xffe6bf), srgb(0xff9a1f)
def dreh(P, tl, C, t):
    return turn(P, np.array([0, 0, 1.0]), "z", C("kopf", tl), smooth(0.955, 0.965, P[:, 2]))
fig.parent = dreh
V, F = lathe([0.08, 0.10, 0.30, 0.65, 1.00, 1.30, 1.55, 1.66], [0.004, 0.32, 0.55, 0.61, 0.57, 0.54, 0.34, 0.004], 120, 100, 0.88)
b = Part(fig, "koerper", V, F, M["haut"], BR * 0.5)
EX, EZ, ER = 0.225, 1.26, 0.20
G = Gesicht(fig, b, EX, EZ, ER, 0xf0a010, 0xe0a060, brow=None, yaw=0.10, lash=0x3a2010)
def L_(R):
    schleier = np.minimum(np.hypot(R[:, 0] - EX, R[:, 2] - EZ), np.hypot(R[:, 0] + EX, R[:, 2] - EZ))
    L = np.where((schleier < 0.34) & (R[:, 1] < 0), 0.06, 0.105)
    ohr = np.exp(-((np.abs(R[:, 0]) - 0.33) / 0.07) ** 2) * smooth(1.42, 1.50, R[:, 2]) * smooth(0.22, 0.05, np.abs(R[:, 1] + 0.05))
    return Gesicht.frei(R, L + 0.26 * ohr, EX, EZ, ER) * smooth(0.06, 0.14, R[:, 2])
def col(R):
    x, z = R[:, 0], R[:, 2]
    v = R[:, 1] < 0
    band = 0.5 + 0.5 * np.sin(z * 34 + 1.5 * np.sin(x * 14))
    c = BR * (1 - 0.35 * band[:, None]) + HE * 0.35 * band[:, None]
    bauch = (smooth(1.05, 0.92, np.hypot(x / 0.40, (z - 0.52) / 0.42)) * v)[:, None]
    # Federmuster am Bauch: kleine Bögen
    m = smooth(0.18, 0.10, np.abs(((z * 9 + 0.5 * np.cos(x * 2 * math.pi * 6)) % 1) - 0.5))[:, None]
    c = c * (1 - bauch) + (CR * (1 - 0.6 * m) + HE * 0.6 * m) * bauch
    for s in (-1, 1):
        d = np.hypot(x - s * EX, z - EZ)
        k = (smooth(0.35, 0.31, d) * v)[:, None]
        c = c * (1 - k) + CR * k
        k = (smooth(0.03, 0.01, np.abs(d - 0.345)) * v)[:, None]
        c = c * (1 - k) + BR * 0.5 * k
    return blush(R, c, [(-.42, 1.02), (.42, 1.02)], 0.09)
def kamm(R):
    x, z = R[:, 0], R[:, 2]
    c = np.stack([0 * x, 0 * x, -0.9 + 0 * x], 1)
    o = smooth(1.40, 1.50, z)[:, None]
    c = c * (1 - o) + np.stack([np.sign(x) * 0.35, 0 * x, 0.7 + 0 * x], 1) * o
    for s in (-1, 1):
        d = np.stack([x - s * EX, 0 * x, z - EZ], 1)
        k = ((np.linalg.norm(d, axis=1) < 0.35) & (R[:, 1] < 0))[:, None]
        c = np.where(k, d * 2.6, c)
    return c
flausch(fig, b, 50000, L_, col, mat="hell", clump=0.75, nclump=1700, comb=kamm, npt=5, radius=0.0042)
# Schnabel: Ober- und Unterteil
sp = G.front(0, 1.14, 0.0)
def schn(auf):
    def an(P, tl, C, t):
        return turn(P, sp + [0, 0.05, 0.02], "x", auf * np.clip(C("open", tl), 0, 1.2))
    return an
V, F = lathe([0.09, 0.05, -0.04, -0.17], [0.004, 0.075, 0.07, 0.004], 30, 26)
V[:, 1] = V[:, 1] * 1.0 - 0.09 - 0.05 * np.clip((0.05 - V[:, 2]) / 0.2, 0, 1) ** 2
Part(fig, "schnabel", V + sp, [f[::-1] for f in F], M["lack"], OR, anim=schn(-0.18))
V, F = lathe([0.0, -0.03, -0.09, -0.13], [0.004, 0.055, 0.04, 0.004], 30, 20)
V[:, 1] -= 0.055
Part(fig, "unterschnabel", V + sp, [f[::-1] for f in F], M["lack"], OR * 0.75, anim=schn(0.42))
fig.parent = None
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.52, 0.0, 0.90])
    an = arm_anim(n, p0, s, 0.5)
    U, F = sphere(50, 36)
    P = U * [0.11, 0.26, 0.36]
    P = P @ rot("y", -s * 0.22).T + p0 + [s * 0.10, -0.02, -0.24]
    w = Part(fig, "fluegel", P, F, M["haut"], BR * 0.5, anim=an)
    flausch(fig, w, 13000, 0.11, lambda R: np.where((np.sin(R[:, 2] * 30) > 0.2)[:, None], HE, BR * 0.9), mat="hell", clump=0.8, nclump=330, comb=(0, 0, -1.0), npt=5, radius=0.0045, swing=0.05)
    for i in (-1, 0, 1):
        pill(fig, "zeh", (s * 0.22 + 0.02 * i, -0.26, 0.06), (s * 0.22 + 0.095 * i, -0.50 + 0.03 * abs(i), 0.045), 0.055, 0.04, "lack", OR, nu=18)
if __name__ == "__main__":
    los(fig, C, "eule", 3.0, 1.2)
