"""Kürbi: Tippen: wackelt, der Deckel springt hoch und dreht sich, Funken fliegen heraus, dann kichert er."""
from kit import *
tap = {**FACE(c=0.42, l=1.15, a=1.4, b=2.4), **HOP(0.16, c=0.42, l=0.98, spin=0, sq=0.17), **ARMS(1.5, c=0.42, l=1.1, a=1.4, n=4, st=0.24, low=0.6),
       "roll": [(0, 0), (0.10, 0.10), (0.20, -0.10), (0.30, 0.08), (0.40, 0), (1.35, 0)] + [(1.45 + 0.12 * i, 0.07 * (-1) ** i) for i in range(8)] + [(2.5, 0), (2.8, 0)],
       "deckel": [(0, 0), (0.42, 0), (0.60, 0.34), (0.78, 0.48), (0.96, 0.34), (1.14, 0), (1.19, -0.02), (1.27, 0.05), (1.36, 0), (2.8, 0)],
       "dreh": [(0, 0), (0.44, 0), (1.12, 6.283), (2.8, 6.283)]}
C, fig = start(tap, rollh=0.1)
S, ZC = np.array([0.86, 0.76, 0.63]), 0.68
def form(U, k=1.0):
    an = np.arctan2(U[:, 1], U[:, 0])
    e = np.sqrt(np.clip(1 - U[:, 2] ** 2, 0, 1))
    rib = 1 - 0.10 * e * (1 - np.abs(np.sin(5 * an)) ** 0.55)
    V = U * S * (rib * k)[:, None]
    V[:, 2] -= 0.10 * np.exp(-(e / 0.35) ** 2) * np.sign(U[:, 2])
    return V + [0, 0, ZC], np.abs(np.sin(5 * an)) ** 0.55 * e + 1 - e
U, F = sphere(200, 90)
V, tief = form(U)
col = srgb(0xe85a0c) * (1 - tief[:, None]) + srgb(0xff8f1f) * tief[:, None]
b = Part(fig, "kuerbis", V, F, M["vinyl"], blush(V, col, [(-.44, .58), (.44, .58)], 0.14, 0xff4f5e))
Gesicht(fig, b, 0.23, 0.80, 0.165, 0x3f8f2a, 0xff8a1c, mz=0.50, mw=0.24, mh=0.20, teeth=1, lidmat="vinyl", brow=0x8a3a08, off=0.012)
def lid(P, tl, C, t):
    P = turn(P, np.array([0, 0, 1.2]), "z", C("dreh", tl))
    P = turn(P, np.array([0, 0, 1.2]), "y", 0.5 * C("deckel", tl))
    return P + np.stack([0 * tl, 0 * tl, C("deckel", tl)], 1)
def cap(k, edge, n=30):
    a = np.linspace(0, 2 * math.pi, 200, endpoint=False)
    rows = [np.stack([np.sin(q * edge(a)) * np.cos(a), np.sin(q * edge(a)) * np.sin(a), np.cos(q * edge(a))], 1) for q in np.linspace(1, 0.004, n)]
    return form(np.concatenate(rows), k), grid_faces(200, n, True)
(GV, _), GF = cap(1.004, lambda a: 0.58 + 0 * a)
Part(fig, "glut", GV, GF, M["leucht"], srgb(0xffd23a))
(DV, tief), DF = cap(1.03, lambda a: 0.66 + 0.09 * np.sign(np.sin(8 * a)) * np.abs(np.sin(8 * a)) ** 0.7)
Part(fig, "deckel", DV, DF, M["vinyl"], srgb(0xe0560c) * (1 - tief[:, None]) + srgb(0xff9626) * tief[:, None], anim=lid)
q = np.linspace(0, 1, 40)
an = np.linspace(0, 2 * math.pi, 40)
pipe(fig, "stiel", np.stack([0.02 + 0.16 * q ** 2, 0 * q, 1.17 + 0.34 * q], 1), 0.085 * (1 - 0.45 * q) + 0.05 * (1 - q) ** 6, "holz", srgb(0x5f8f2c), lid, 20)
q = np.linspace(0, 1, 90)
pipe(fig, "ranke", np.stack([-0.04 - 0.30 * q, -0.05 - 0.07 * np.cos(q * 20) * q, 1.24 + 0.10 * q + 0.07 * np.sin(q * 20) * q], 1), 0.014, "vinyl", srgb(0x6fae3a), lid, 10)
def blatt(fig, c, ang, L, anim):
    U, F = sphere(40, 24)
    P = U * [L, L * 0.55, 0.018]
    P[:, 0] *= 1 + 0.18 * np.cos(4 * np.arctan2(U[:, 1], U[:, 0]))
    P[:, 2] += 0.25 * P[:, 0] ** 2 / L - 0.4 * np.abs(P[:, 1]) * 0.3
    P = P @ rot("x", 1.1).T @ rot("y", ang).T + c
    Part(fig, "blatt", P, F, M["vinyl"], srgb(0x5fa534), anim=anim)
blatt(fig, np.array([0.20, -0.12, 1.25]), 0.3, 0.17, lid)
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.80, -0.12, 0.66])
    an_ = arm_anim(n, p0, s)
    q = np.linspace(0, 1, 30)
    pipe(fig, "arm", p0 + np.stack([s * 0.30 * q, -0.10 * q, -0.16 * np.sin(q * 2.2)], 1), 0.034, "vinyl", srgb(0x5fa534), an_)
    blatt(fig, p0 + [s * 0.38, -0.12, -0.10], -s * 0.5, 0.13, an_)
    ell(fig, "fuss", (s * 0.30, -0.42, 0.08), (0.17, 0.22, 0.09), "vinyl", srgb(0x4c8a2a))
SV, SF = star_shape(5, 0.5, 0.35)
N = 14
bits = Bits(fig, SV, SF, N, M["leucht"], [srgb(0xffe066), srgb(0xffb52e), srgb(0xfff3b0)])
g = np.random.default_rng(2)
vx, vz, st = g.uniform(-1.1, 1.1, N), g.uniform(1.7, 2.6, N), g.uniform(0.46, 0.75, N)
def fx(t, C):
    k = np.clip(t - st, 0, 1.0) if C.mode == "tap" else np.zeros(N)
    P = np.stack([vx * k, -0.2 + 0 * k, 1.2 + vz * k - 2.6 * k ** 2], 1)
    bits.set(P, 0.075 * smooth(0, 0.08, k) * smooth(0.95, 0.6, k), k * 6 + vx, k * 5)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "kuerbis", 2.9, 1.16)
