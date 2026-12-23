"""Trödel: Faultier am Ast. Tippen: lässt langsam eine Hand los, winkt in Zeitlupe, schaukelt und macht die Augen zu."""
from kit import *
tap = {"open": [(0, 0), (0.5, 0.25), (1.6, 0.3), (2.0, 0.1), (3.4, 0)], "grin": [(0, 0), (0.7, 0.35), (2.6, 0.35), (3.4, 0)],
       "lid": [(0, 0), (0.3, 0.75), (0.65, 0.1), (1.7, 0.2), (2.0, 1), (2.7, 1), (3.0, 0.1), (3.4, 0)], "wide": [(0, 0), (3.4, 0)],
       "roll": [(0, 0), (0.55, 0.05), (1.15, -0.10), (1.75, 0.09), (2.35, -0.06), (2.9, 0.02), (3.4, 0)],
       "armR": [(0, 0), (0.25, 0.0), (0.75, -0.72), (1.1, -0.45), (1.45, -0.75), (1.8, -0.45), (2.15, -0.70), (2.75, -0.05), (2.95, 0), (3.4, 0)],
       "bein": [(0, 0), (0.7, 0.15), (1.3, -0.2), (1.9, 0.2), (2.5, -0.1), (3.4, 0)]}
C, fig = start(tap, {"squash": [], "lean": [], "nod": [], "yaw": [], "roll": [(0.045, 1, 0)], "armR": [], "bein": [(0.10, 1, 0.1)]}, T=3.4, rollh=2.28)
BR, HE, DU = srgb(0xa98a68), srgb(0xf4e3c4), srgb(0x6d4c35)
fest = lambda P, tl, C, t: P
def frei(p): p.free = True; return p
q = np.linspace(0, 1, 60)
frei(pipe(fig, "ast", np.stack([-1.22 + 2.44 * q, 0.03 + 0 * q, 2.30 + 0.05 * np.sin(q * 5)], 1), 0.095 * (1 + 0.07 * np.sin(q * 31) + 0.05 * np.sin(q * 53)) * np.sqrt(np.clip(1.0 - np.abs(2 * q - 1) ** 14, 0.02, 1)), "holz", srgb(0x7a5233), fest, 22))
def blatt(c, a, L):
    U, F = sphere(36, 20)
    P = U * [L, L * 0.45, 0.014]; P[:, 0] *= 1 - 0.25 * U[:, 0]; P[:, 2] -= 0.3 * P[:, 0] ** 2 / L
    P = P @ rot("x", 1.0).T @ rot("y", a).T + c
    frei(Part(fig, "blatt", P, F, M["vinyl"], srgb(0x6fb845), anim=lambda P, tl, C, t: turn(P, np.array(c), "y", 0.08 * math.sin(phase(C, t, 1) + a))))
for c, a, L in (((-0.98, -0.10, 2.42), 0.6, .16), ((-1.14, -0.10, 2.22), 2.4, .14), ((0.95, -0.10, 2.43), -0.3, .17), ((1.12, -0.10, 2.24), 1.0, .14), ((0.15, -0.08, 2.44), -0.9, .13)):
    blatt(c, a, L)
b = ell(fig, "koerper", (0, 0, 0.98), (0.50, 0.43, 0.56), "haut", BR * 0.6, nu=70, nv=50)
flausch(fig, b, 26000, 0.13, lambda R: np.where(((np.hypot(R[:, 0] / 0.30, (R[:, 2] - 0.90) / 0.36) < 1) & (R[:, 1] < 0))[:, None], HE * 0.85, BR), clump=0.65, nclump=500, comb=(0, 0, -0.9), npt=5, swing=0.05)
k = ell(fig, "kopf", (0, -0.12, 1.56), (0.46, 0.40, 0.38), "haut", BR * 0.6, nu=100, nv=70)
EX, EZ, ER = 0.165, 1.60, 0.115
G = Gesicht(fig, k, EX, EZ, ER, 0x4a2c16, 0x6d4c35, mz=1.375, mw=0.14, mh=0.12, off=0.05, brow=None, open_=62)
def kopfcol(R):
    x, z, v = R[:, 0], R[:, 2], R[:, 1] < -0.1
    d = np.hypot(x / 0.385, (z - 1.54) / 0.285)
    m = (smooth(1.05, 0.95, d) * v)[:, None]
    c = BR * (1 - m) + HE * m
    for s in (-1, 1):       # dunkle Augenflecken, nach außen gezogen
        u = (x - s * 0.205) * math.cos(0.35) + s * (z - 1.585) * math.sin(0.35)
        w = -(x - s * 0.205) * math.sin(0.35) * s + (z - 1.585) * math.cos(0.35)
        m = (smooth(1.08, 0.92, np.hypot(u / 0.185, w / 0.105)) * v)[:, None]
        c = c * (1 - m) + DU * m
    return blush(R, c, [(-.27, 1.43), (.27, 1.43)], 0.08)
def kopflen(R):
    d = np.hypot(R[:, 0] / 0.385, (R[:, 2] - 1.54) / 0.285)
    return Gesicht.frei(R, np.where(R[:, 1] < -0.1, 0.045 + 0.09 * smooth(0.9, 1.15, d), 0.135), EX, EZ, ER)
flausch(fig, k, 32000, kopflen, kopfcol, clump=0.55, nclump=1100, comb=lambda R: np.stack([R[:, 0] * 0.8, 0 * R[:, 0], -0.35 + 0 * R[:, 0]], 1), npt=5, mask=G.mask(0.03))
ell(fig, "nase", G.front(0, 1.475, 0.05), (0.082, 0.06, 0.055), "lack", srgb(0x3a2418))
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.36, 0.05, 1.22]); p1 = np.array([s * 0.60, 0.0, 2.12])
    an = (lambda P, tl, C, t, p0=p0: turn(P, p0, "y", -C("armR", tl))) if s > 0 else None
    a = pill(fig, "arm", p0, p1, 0.13, 0.095, "haut", BR * 0.6, an)
    flausch(fig, a, 12000, 0.11, BR, clump=0.65, nclump=260, comb=(0, 0, -0.9), npt=5, swing=0.06)
    for i in (-1, 0, 1):        # drei Krallen, um den Ast gelegt
        w = np.linspace(-0.4, 2.5, 18)
        c = p1 + [s * 0.02 + 0.062 * i, 0, 0.16]
        pipe(fig, "kralle", c + np.stack([0 * w, -0.135 * np.cos(w - 0.5), 0.135 * np.sin(w - 0.5)], 1), 0.028 * (1 - 0.6 * np.linspace(0, 1, 18) ** 2), "lack", srgb(0xf7ecd2), an, 10)
    b0 = np.array([s * 0.26, -0.10, 0.62])
    bn = lambda P, tl, C, t, b0=b0, s=s: turn(P, b0, "y", s * 0.4 * C("bein", tl) + 0.6 * C("bein", tl - 0.05))
    a = pill(fig, "bein", b0, (s * 0.33, -0.22, 0.30), 0.14, 0.115, "haut", BR * 0.6, bn)
    flausch(fig, a, 7500, 0.10, BR, clump=0.65, nclump=170, comb=(0, 0, -0.9), npt=5, swing=0.06)
    for i in (-1, 0, 1):
        pill(fig, "kralle", (s * 0.34 + 0.06 * i, -0.28, 0.22), (s * 0.345 + 0.065 * i, -0.34, 0.09), 0.03, 0.014, "lack", srgb(0xf7ecd2), bn, 10)
if __name__ == "__main__":
    los(fig, C, "faultier", 2.95, 1.27)
