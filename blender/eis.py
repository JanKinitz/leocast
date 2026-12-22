"""Schlecki: zwei Kugeln in der Waffel. Tippen: die obere Kugel hüpft hoch und dreht sich, die Kirsche fliegt noch höher."""
from kit import *
tap = {**FACE(c=0.26, l=1.02, a=1.35, b=2.35), **HOP(0.06, c=0.26, l=0.78, spin=0, sq=0.20), **ARMS(1.5, c=0.26, l=1.02, a=1.35, n=4, st=0.24, wave="beide"),
       "kugel": [(0, 0), (0.24, -0.04), (0.46, 0.15), (0.62, 0.21), (0.78, 0.15), (1.0, 0), (1.06, -0.05), (1.16, 0.02), (1.28, 0), (2.8, 0)],
       "dreh": [(0, 0), (0.28, 0), (0.98, 6.283), (2.8, 6.283)],
       "kirsche": [(0, 0), (0.28, 0), (0.52, 0.08), (0.72, 0.12), (0.95, 0.07), (1.10, 0), (1.18, 0.05), (1.28, 0), (2.8, 0)],
       "lean": SWAY(1.35, 4, 0.25, 0.14)}
C, fig = start(tap, {"jump": [(0.02, 2, 0.2)]})
MINZ, ROSA, SCHOKO = srgb(0x7fe3c0), srgb(0xff9fc2), srgb(0x5a2c18)
# Waffel mit Rautenmuster
V, F = lathe([0.03, 0.05, 0.50, 0.90, 0.96], [0.004, 0.04, 0.23, 0.385, 0.37], 260, 200)
a = np.arctan2(V[:, 1], V[:, 0])
u, w = a / (2 * math.pi) * 14, V[:, 2] * 7.5
g = np.maximum(np.abs(((u + w) % 1) - 0.5), np.abs(((u - w) % 1) - 0.5)) * 2
g = smooth(0.78, 0.94, g)
V[:, :2] *= (1 + 0.055 * g)[:, None]
Part(fig, "waffel", V, F, M["waffel"], srgb(0xd9903f) * (1 - g[:, None]) + srgb(0xf6c477) * g[:, None])
def kugel(c, r, col, seed, sch=1.0, anim=None, blush_=None):
    from mathutils import noise as mn
    U, F = sphere(130, 90)
    n = np.array([mn.noise(Vector(p * 2.2 + seed)) + 0.5 * mn.noise(Vector(p * 5 + seed)) for p in U])
    an = np.arctan2(U[:, 1], U[:, 0])
    rand = np.exp(-((U[:, 2] + 0.62) / 0.16) ** 2)          # Rüschenrand unten
    k = 1 + 0.03 * n + rand * (0.10 + 0.05 * np.sin(9 * an + seed) + 0.03 * np.sin(17 * an))
    V = U * (r * k)[:, None] * [1, 0.95, 0.92 * sch] + c
    return Part(fig, "kugel", V, F, M["eis"], blush(V, col, blush_ or [(9, 9)], 0.12, 0xff4f7c), anim=anim)
kugel(np.array([0, 0, 1.08]), 0.43, MINZ, 3.0)
for i in range(16):      # Schokostückchen in der Minze
    p = np.random.default_rng(i).normal(size=3); p /= np.linalg.norm(p); p[1] = -abs(p[1])
    if abs(p[2]) < 0.5:
        ell(fig, "stueck", p * 0.425 + [0, 0, 1.08], (0.035, 0.025, 0.028), "vinyl", SCHOKO, nu=12, nv=8)
N0 = np.array([0, 0, 1.40])
def oben(P, tl, C, t):
    P = turn(P, N0, "z", C("dreh", tl))
    return P + np.stack([0 * tl, 0 * tl, C("kugel", tl)], 1)
fig.parent = oben
ZK = 1.64
k = kugel(np.array([0, 0, ZK]), 0.46, ROSA, 8.0, blush_=[(-.32, 1.52), (.32, 1.52)])
G = Gesicht(fig, k, 0.17, 1.68, 0.135, 0x3f8fd0, 0xffb0cc, mz=1.475, mw=0.155, mh=0.14, off=0.012, lidmat="vinyl", brow=0xa8335f, bz=1.86)
# Schokosoße mit Tropfnasen
nu, nv = 200, 40
a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
front_ = np.exp(-((np.angle(np.exp(1j * (a + math.pi / 2)))) / 0.75) ** 2)
kante = 0.78 + 0.13 * np.sin(5 * a) + 0.16 * np.clip(np.sin(8 * a + 1), 0, 1) ** 2 - 0.22 * front_
rows = []
for q in np.linspace(0.004, 1, nv):
    th = q * kante
    r = 0.46 * (1.035 + 0.035 * np.sqrt(np.clip(1 - q ** 6, 0, 1)))
    rows.append(np.stack([np.sin(th) * np.cos(a) * r, np.sin(th) * np.sin(a) * r * 0.95, np.cos(th) * r * 0.92 + ZK], 1))
Part(fig, "sosse", np.concatenate(rows), [f[::-1] for f in grid_faces(nu, nv, True)], M["lack"], SCHOKO)
g_ = np.random.default_rng(5)
for i in range(34):
    an, th = g_.uniform(0, 2 * math.pi), math.sqrt(g_.uniform(0.09, 0.42))
    if math.sin(an) < -0.75 and th > 0.5:
        continue
    d = np.array([math.sin(th) * math.cos(an), math.sin(th) * math.sin(an) * 0.95, math.cos(th) * 0.92])
    t1 = np.cross(d, g_.normal(size=3)); t1 /= np.linalg.norm(t1)
    p = d * 0.50 + [0, 0, ZK]
    pill(fig, "streusel", p - t1 * 0.022, p + t1 * 0.022, 0.0125, 0.0125, "vinyl", srgb([0xffd84f, 0x5fd3ff, 0x7fe36a, 0xff6fae, 0xffffff][i % 5]), nu=8)
def kir(P, tl, C, t):
    return P + np.stack([0 * tl, 0 * tl, C("kirsche", tl)], 1)
ell(fig, "sahne", (0, 0, ZK + 0.45), (0.15, 0.15, 0.06), "eis", srgb(0xfffaf2))
ell(fig, "kirsche", (0, 0, ZK + 0.55), 0.105, "lack", srgb(0xd8142c), kir)
q = np.linspace(0, 1, 24)
pipe(fig, "stiel", np.stack([0.12 * q ** 2, 0 * q, ZK + 0.63 + 0.20 * q], 1), 0.011, "holz", srgb(0x5f8f2c), kir, 8)
fig.parent = None
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.40, -0.10, 1.08])
    an = arm_anim(n, p0, s, 0.35)
    pill(fig, "arm", p0, p0 + [s * 0.24, -0.10, -0.12], 0.042, 0.042, "waffel", srgb(0xe0a050), an)
    ell(fig, "hand", p0 + [s * 0.30, -0.13, -0.15], 0.08, "vinyl", srgb(0xfffaf2), an)
if __name__ == "__main__":
    los(fig, C, "eis", 3.15, 1.42)
