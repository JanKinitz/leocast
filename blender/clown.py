"""Tröti: Tippen: die Nase hupt zweimal, dann jongliert er drei Bälle und lacht."""
from kit import *
tap = {"open": [(0, 0), (0.12, 0.3), (0.28, 0.1), (0.42, 0.35), (0.62, 0.1), (0.85, 0.8)] + [(1.0 + 0.12 * i, 0.95 if i % 2 == 0 else 0.65) for i in range(12)] + [(2.65, 0.05), (3.0, 0)],
       "grin": [(0, 0), (0.12, -0.5), (0.6, -0.3), (0.9, 0.4), (2.4, 0.5), (3.0, 0)],
       "wide": [(0, 0), (0.10, 1), (0.28, 0.3), (0.40, 1), (0.62, 0.3), (0.85, 0.8), (1.5, 0), (3.0, 0)],
       "joy": [(0, 0), (1.55, 0), (1.72, 1), (2.45, 1), (2.62, 0), (3.0, 0)], "lid": [(0, 0), (0.3, 0), (3.0, 0)],
       "lookz": [(0, 0), (0.7, 0), (0.9, 0.5), (1.55, 0.5), (1.7, 0), (3.0, 0)],
       "nase": [(0, 0), (0.08, 0.55), (0.17, -0.15), (0.26, 0), (0.33, 0), (0.41, 0.6), (0.52, -0.15), (0.62, 0), (3.0, 0)],
       "squash": [(0, 0), (0.08, -0.10), (0.20, 0.05), (0.33, 0), (0.41, -0.12), (0.55, 0.06), (0.72, -0.06)] + [(0.85 + 0.14 * i, 0.03 * (-1) ** i) for i in range(12)] + [(2.6, 0), (3.0, 0)],
       "lean": [(0, 0), (0.7, 0)] + [(0.92 + 0.28 * i, 0.10 * (-1) ** i) for i in range(6)] + [(2.6, 0), (3.0, 0)],
       "armL": [(0, 0), (0.70, 0.1)] + [(0.84 + 0.14 * i, (0.75, 0.25)[i % 2]) for i in range(12)] + [(2.6, 0.1), (3.0, 0)],
       "armR": [(0, 0), (0.70, 0.1)] + [(0.84 + 0.14 * i, (0.25, 0.75)[i % 2]) for i in range(12)] + [(2.6, 0.1), (3.0, 0)]}
C, fig = start(tap, T=3.0)
HAUT, LILA, GELB, ROT, BLAU = srgb(0xffd2b0), srgb(0x7b4fd8), srgb(0xffc92e), srgb(0xf0343f), srgb(0x2f9fe8)
def punkte(V):
    U = (V - [0, 0, 0.62]) / [0.60, 0.54, 0.52]
    c = np.array(np.broadcast_to(LILA, V.shape), float)
    n = 34
    i = np.arange(n) + 0.5
    ph, th = np.pi * (1 + 5 ** 0.5) * i, np.arccos(1 - 2 * i / n)
    D = np.stack([np.cos(ph) * np.sin(th), np.sin(ph) * np.sin(th), np.cos(th)], 1)
    for j, d in enumerate(D):
        k = smooth(0.17, 0.145, np.linalg.norm(U - d, axis=1))[:, None]
        c = c * (1 - k) + (GELB, BLAU, srgb(0xff6fae), srgb(0x5fd36a))[j % 4] * k
    return c
ell(fig, "bauch", (0, 0, 0.62), (0.60, 0.54, 0.52), "filz", punkte, nu=160, nv=110)
nu, nv = 240, 14                                           # Rüschenkragen
a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
rows = [np.stack([np.cos(a) * r, np.sin(a) * r * 0.92, 1.07 + 0.07 * k * np.sin(14 * a) - 0.05 * k], 1) for k, r in zip(np.linspace(0, 1, nv), np.linspace(0.20, 0.60, nv))]
for lage, (sc, dz, h) in enumerate(((1.0, 0.0, 0xfff7ea), (0.84, 0.07, 0xffd84f))):
    V = np.concatenate(rows) * [sc, sc, 1] + [0, 0, dz]
    Part(fig, "kragen", V, grid_faces(nu, nv, True), M["filz"], srgb(h))
def gesicht(V):
    c = np.array(np.broadcast_to(HAUT, V.shape), float)
    d = np.hypot(V[:, 0] / 0.30, (V[:, 2] - 1.32) / 0.155)
    k = (smooth(1.05, 0.95, d) * (V[:, 1] < 0))[:, None]
    c = c * (1 - k) + srgb(0xfffaf2) * k
    return blush(V, c, [(-.34, 1.42), (.34, 1.42)], 0.12, 0xff6a80)
k = ell(fig, "kopf", (0, 0, 1.52), (0.48, 0.44, 0.45), "haut", gesicht, nu=110, nv=80)
G = Gesicht(fig, k, 0.165, 1.63, 0.13, 0x3f9f4f, 0x7fc4f5, mz=1.31, mw=0.19, mh=0.15, off=0.012, brow=0xd8581f)
c0 = G.front(0, 1.485, 0.06)
def hupe(P, tl, C, t):
    f = float(C("nase", t))
    return (P - c0) * [1 + f * 0.8, 1 - f * 0.4, 1 + f * 0.5] + c0
ell(fig, "nase", c0, 0.10, "lack", ROT, hupe)
def locken(P, tl, C, t):
    w = np.clip((np.abs(P[:, 0]) - 0.40) / 0.3, 0, 1)
    return P + np.stack([0 * w, 0 * w, 0.8 * w * np.clip(C("squash", tl - 0.10) - C("squash", tl), -0.15, 0.15)], 1)
for s, n in ((-1, "armL"), (1, "armR")):
    for i, (x, y, z, r) in enumerate(((0.52, 0.06, 1.66, 0.17), (0.56, 0.05, 1.46, 0.15), (0.42, 0.10, 1.84, 0.14))):
        h = ell(fig, "haar", (s * x, y, z), r, "haut", srgb(0xc84a10), locken)
        flausch(fig, h, 7000, 0.10, srgb((0xff7a1a, 0xff8f2a, 0xff6a14)[i]), mat="fell", clump=0.8, nclump=130, npt=5, comb=(0, 0, 0.05), swing=0.04)
    p0 = np.array([s * 0.50, -0.12, 0.86]); p1 = np.array([s * 0.70, -0.40, 0.72])
    an = arm_anim(n, p0, s)
    pill(fig, "arm", p0, p1, 0.115, 0.12, "filz", lambda V, p0=p0, p1=p1: np.where((np.sin(((V - p0) @ (p1 - p0)) / 0.12 * 3.6) > 0)[:, None], GELB, LILA), an)
    ell(fig, "handschuh", p1 + [s * 0.05, -0.10, 0.02], 0.115, "filz", srgb(0xfffaf2), an)
    ell(fig, "daumen", p1 + [-s * 0.05, -0.13, 0.10], (0.04, 0.04, 0.06), "filz", srgb(0xfffaf2), an)
    ell(fig, "schuh", (s * 0.34, -0.26, 0.12), (0.22, 0.36, 0.13), "lack", ROT)
    ell(fig, "sohle", (s * 0.34, -0.26, 0.045), (0.235, 0.375, 0.05), "lack", srgb(0xfffaf2))
# Hütchen
V, F = lathe([1.88, 1.90, 2.10, 2.32], [0.20, 0.185, 0.095, 0.012], 60, 50)
an_ = np.arctan2(V[:, 1], V[:, 0]) + V[:, 2] * 9
def kipp(P, tl, C, t):
    w = np.clip((P[:, 2] - 1.9) / 0.4, 0, 1)
    return turn(P, np.array([0, 0, 1.9]), "y", 0.20 + np.clip(2 * (C("lean", tl - 0.12) - C("lean", tl)), -0.3, 0.3) * w)
Part(fig, "hut", V, F, M["filz"], np.where((np.sin(an_ * 1) > 0)[:, None], GELB, BLAU), anim=kipp)
bo = ell(fig, "bommel", (0, 0, 2.34), 0.05, "filz", ROT, kipp)
flausch(fig, bo, 3500, 0.05, srgb(0xff4a55), nclump=200)
# drei Bälle
U, F = sphere(36, 24)
bits = Bits(fig, U, F, 3, M["lack"], [ROT, BLAU, GELB])
bits.p.set_col(np.concatenate([np.where((np.abs(U[:, 2]) < 0.28)[:, None], srgb(0xfffaf2), c) for c in (ROT, BLAU, GELB)]))
def fx(t, C):
    P, sz = np.zeros((3, 3)), np.zeros(3)
    if C.mode == "tap":
        for i in range(3):
            t0 = 0.72 + 0.28 * i
            k = (t - t0) / 0.84
            if k < 0 or t > 2.62:
                continue
            u, m = k % 1.0, int(k)
            seite = 1 if (m + i) % 2 == 0 else -1
            P[i] = [seite * 0.80 * (1 - 2 * u), -0.62, 0.95 + 4 * 1.42 * u * (1 - u)]
            sz[i] = 0.10 * smooth(t0, t0 + 0.1, t) * smooth(2.62, 2.48, t)
    bits.set(P, sz, np.full(3, t * 5) + np.arange(3), np.zeros(3))
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "clown", 3.05, 1.27)
