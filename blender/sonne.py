"""Sunny: Plüschsonne mit wandernden Strahlen. Tippen: Strahlen wirbeln, Sonnenbrille fällt aufs Gesicht, cooles Wippen."""
from kit import *
tap = {**FACE(c=0.22, l=0.84, a=2.0, b=2.6, n=3, T=3.0), **HOP(0.16, l=0.84, spin=0, T=3.0, sq=0.2),
       "ray": [(0, 0), (0.22, -0.25), (1.0, 6.283 * 0.75), (1.2, 6.283 * 0.75 - 0.12), (1.35, 6.283 * 0.75), (3.0, 6.283 * 0.75)],
       "lang": [(0, 0), (0.22, -0.25), (0.45, 0.45), (0.85, 0.25), (1.0, 0), (1.18, 0.22), (1.42, 0.02), (1.65, 0.22), (1.88, 0.02), (2.11, 0.22), (2.34, 0.02), (2.6, 0), (3.0, 0)],
       "brille": [(0, 1.0), (0.62, 1.0), (1.02, 0.0), (1.08, 0.05), (1.16, 0), (2.42, 0), (2.72, 1.0), (3.0, 1.0)],
       "lean": [(0, 0), (1.1, 0)] + [(1.3 + 0.23 * i, 0.11 * (-1) ** i) for i in range(6)] + [(2.65, 0), (3.0, 0)],
       "armL": [(0, 0), (0.2, -0.4), (0.42, 1.2), (0.8, 0.9), (1.05, 0.3), (1.3, 1.2), (1.53, 0.4), (1.76, 1.2), (1.99, 0.4), (2.22, 1.2), (2.6, 0.1), (3.0, 0)],
       "armR": [(0, 0), (0.2, -0.4), (0.42, 1.2), (0.8, 0.9), (1.05, 0.3), (1.3, 0.4), (1.53, 1.2), (1.76, 0.4), (1.99, 1.2), (2.22, 0.4), (2.6, 0.1), (3.0, 0)]}
tap["joy"] = [(0, 0), (2.38, 0), (2.5, 1), (2.72, 1), (2.88, 0), (3.0, 0)]
tap["open"] = [(0, 0), (0.2, 0.08), (0.38, 1), (0.78, 0.8), (0.95, 0.2), (1.1, 0.5), (1.3, 0.35), (1.95, 0.35), (2.05, 0.9), (2.17, 0.6), (2.27, 0.95), (2.4, 0.6), (2.5, 0.9), (2.75, 0.1), (3.0, 0)]
tap["grin"] = [(0, 0), (0.4, 0.2), (1.2, 0.7), (2.4, 0.7), (3.0, 0)]
C, fig = start(tap, {"jump": [(0.035, 2, 0.2)], "ray": [lambda t: 2 * math.pi / 12 * 2 * t / T_I]}, T=3.0, rollh=1.1)
ZC = 1.12
GELB, OR = srgb(0xffd630), srgb(0xff9416)
b = ell(fig, "sonne", (0, 0, ZC), (0.60, 0.50, 0.60), "haut", GELB * 0.8, nu=100, nv=70)
G = Gesicht(fig, b, 0.20, 1.24, 0.155, 0xa0591a, 0xffd033, mz=0.97, mw=0.19, mh=0.18, off=0.05, brow=0xd9791a, boff=0.045)
def bcol(R):
    d = np.hypot(R[:, 0], R[:, 2] - ZC)
    k = smooth(0.25, 0.62, d)[:, None]
    return blush(R, srgb(0xffe860) * (1 - k) + srgb(0xffb824) * k, [(-.36, 1.02), (.36, 1.02)], 0.115, 0xff6f70)
flausch(fig, b, 42000, lambda R: Gesicht.frei(R, 0.05 + 0 * R[:, 0], 0.20, 1.24, 0.155), bcol, mat="sonnig", clump=0.35, nclump=3000, comb=lambda R: np.stack([R[:, 0], 0 * R[:, 0], R[:, 2] - ZC], 1) * 0.5, npt=4, mask=G.mask(0.03))
c0 = np.array([0, 0.06, ZC])
for i in range(12):
    a, gross = 2 * math.pi * i / 12, i % 2 == 0
    L = 0.36 if gross else 0.25
    def strahl(P, tl, C, t, a=a, i=i):
        k = 1 + C("lang", tl) + 0.10 * np.sin(phase(C, t, 2) + i * math.pi * 2 / 3)
        d = np.array([math.sin(a), 0, math.cos(a)])
        r = (P - c0) @ d
        P = P + (np.maximum(r - 0.55, 0) * (k - 1))[:, None] * d
        return turn(P, c0, "y", C("ray", tl))
    V, F = lathe([0, 0.05, 0.4 * L, 0.8 * L, L], [0.12, 0.135, 0.115 if gross else 0.10, 0.06, 0.006], 36, 34)
    V = V * [1.0, 0.75, 1] + [0, 0, 0.56]
    p = Part(fig, "strahl", V @ rot("y", a).T + c0, F, M["haut"], OR if gross else srgb(0xffb52a), anim=strahl)
    flausch(fig, p, 3000, 0.035, srgb(0xff9a1f) if gross else srgb(0xffc23a), mat="sonnig", nclump=260, comb=np.array([math.sin(a), 0, math.cos(a)]) * 0.5)
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.46, -0.28, 0.92])
    an = arm_anim(n, p0, s, 0.35)
    pill(fig, "arm", p0, p0 + [s * 0.20, -0.14, -0.08], 0.055, 0.055, "filz", OR, an)
    ell(fig, "hand", p0 + [s * 0.28, -0.18, -0.10], 0.095, "filz", srgb(0xfffaf0), an)
    ell(fig, "daumen", p0 + [s * 0.25, -0.22, 0.0], (0.035, 0.035, 0.05), "filz", srgb(0xfffaf0), an)
# Sonnenbrille: kommt von oben, sonst unsichtbar
def brille(P, tl, C, t):
    f = float(C("brille", t))
    c = np.array([0, -0.6, 1.24])
    sc = float(smooth(1.0, 0.75, f))
    P = (P - c) * sc + c
    return P + np.array([0, -0.10 * f, 1.05 * f])
C.idle["brille"] = [lambda t: 0 * t + 1.0]
tap2 = C.tap["brille"]
C.tap["brille"] = lambda t: tap2(t) - 1.0
for s in (-1, 1):
    U, F = sphere(60, 40)
    V = np.sign(U) * np.abs(U) ** 0.72 * [0.205, 0.045, 0.165]
    V[:, 0] *= 1 + 0.12 * V[:, 2] / 0.165
    V = V @ rot("z", s * 0.20).T + G.front(s * 0.215, 1.235, 0.12)
    glanz = smooth(0.03, 0.0, np.abs((V[:, 0] - s * 0.215) - 0.7 * (V[:, 2] - 1.235) + 0.05)) * 0.5
    Part(fig, "glas", V, F, M["lack"], srgb(0x17131f) + glanz[:, None] * 0.6, anim=brille)
q = np.linspace(-1, 1, 20)
y = G.front(0, 1.27, 0.14)[1]
pipe(fig, "steg", np.stack([0.07 * q, y + 0 * q, 1.29 + 0.02 * (1 - q ** 2)], 1), 0.022, "lack", srgb(0xe8344a), brille)
for s in (-1, 1):
    pipe(fig, "buegel", np.stack([s * np.linspace(0.38, 0.60, 8), np.linspace(y + 0.12, 0.05, 8), np.full(8, 1.29)], 1), 0.02, "lack", srgb(0xe8344a), brille)
if __name__ == "__main__":
    los(fig, C, "sonne", 2.9, 1.18)
