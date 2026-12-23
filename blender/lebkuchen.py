"""Krümel: Lebkuchenmann. Tippen: dreht sich gemütlich, Puderzucker rieselt, er schaut hoch und lächelt."""
from kit import *
tap = {"open": [(0, 0), (0.4, 0.1), (1.2, 0.4), (1.6, 0.3), (2.0, 0.1), (3.3, 0)], "grin": [(0, 0), (1.2, 0.2), (2.6, 0.4), (3.3, 0)],
       "joy": [(0, 0), (1.95, 0), (2.2, 1), (2.75, 1), (2.95, 0), (3.3, 0)], "lid": [(0, 0), (3.3, 0)], "wide": [(0, 0), (1.1, 0), (1.35, 0.8), (1.9, 0), (3.3, 0)],
       "lookz": [(0, 0), (1.15, 0), (1.35, 0.45), (1.8, 0.4), (2.0, 0), (3.3, 0)],
       "yaw": [(0, 0), (0.22, -0.3), (1.15, 6.40), (1.35, 6.24), (1.5, 6.283), (3.3, 6.283)],
       "squash": [(0, 0), (0.22, -0.09), (0.5, 0.05), (1.1, 0.02), (1.25, -0.06), (1.45, 0.02), (1.7, 0), (3.3, 0)], "jump": [(0, 0), (0.25, 0), (0.6, 0.08), (0.95, 0.07), (1.2, 0), (3.3, 0)],
       "lean": SWAY(2.0, 2, 0.4, 0.08, 3.3), "armL": [(0, 0), (0.22, -0.2), (0.6, 0.8), (1.0, 0.7), (1.3, 0.5), (2.6, 0.45), (3.3, 0)], "armR": [(0, 0), (0.22, -0.2), (0.6, 0.8), (1.0, 0.7), (1.3, 0.5), (2.6, 0.45), (3.3, 0)],
       "zucker": [(0, 0), (0.5, 0), (0.9, 1), (2.4, 1), (3.0, 0), (3.3, 0)]}
C, fig = start(tap, T=3.3)
TEIG, DU, GUSS = srgb(0xc27a3c), srgb(0x9a5624), srgb(0xfffaf4)
teig = mat_basic("teig", rough=0.75, sss=0.15, bump=(26, 0.35, 0.02), sheen=0.2)
M["teig"] = teig; M["guss"] = mat_basic("guss", rough=0.35, coat=0.35, sss=0.3)
def kiss(V, F, c, s, n=2.6):      # kissenförmig flach: Superellipsoid in y
    return V
def flach(name, c, s, anim=None, col=None):
    U, F = sphere(110, 74)
    V = U.copy(); V[:, 1] = np.sign(U[:, 1]) * np.abs(U[:, 1]) ** 0.55
    V = V * s + c
    rand = smooth(0.35, 0.05, np.abs(U[:, 1]))[:, None]
    cc = TEIG * (1 - 0.6 * rand) + DU * 0.6 * rand
    return Part(fig, name, V, F, teig, col(V, cc) if col else cc, anim=anim)
flach("bauch", np.array([0, 0, 0.78]), np.array([0.43, 0.19, 0.46]))
k = flach("kopf", np.array([0, 0, 1.55]), np.array([0.53, 0.215, 0.49]), col=lambda V, c: blush(V, c, [(-.34, 1.42), (.34, 1.42)], 0.10, 0xff6f6a, 0.7))
G = Gesicht(fig, k, 0.185, 1.60, 0.135, 0x5a2f14, 0xb8733a, mz=1.345, mw=0.16, mh=0.15, lidmat="haut", brow=None, off=0.014, yaw=0.05, sink=0.40)
def guss(name, pts, r=0.024, an=None, closed=False):
    pts = np.asarray(pts, float)
    pipe(fig, name, pts, r, "guss", GUSS, an, 12)
q = np.linspace(-1, 1, 40)
for s in (-1, 1):                     # Brauen aus Zuckerguss
    c = G.front(s * 0.20, 1.80, 0.012)
    pipe(fig, "braue", np.stack([c[0] + 0.075 * q, c[1] + 0.0 * q, c[2] - 0.03 * q ** 2], 1), 0.017, "guss", GUSS, lambda P, tl, C, t: P + np.array([0, 0, 0.04]) * C("wide", tl)[:, None], 10)
w = np.linspace(0, 1, 60)             # Locke auf der Stirn
pipe(fig, "locke", np.stack([(0.09 * (1 - w)) * np.cos(w * 9 + 1.6) + 0.0, G.front(0, 1.90, 0.012)[1] + 0 * w, 1.915 + (0.075 * (1 - w)) * np.sin(w * 9 + 1.6)], 1), 0.017, "guss", GUSS, nu=10)
bb = fig.bvh(fig.parts[0])
v = lambda x, z, off=0.012: np.array([x, bb.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0].y - off, z])
for z, h in ((0.98, 0xe8344a), (0.79, 0x4fb84a), (0.60, 0xe8344a)):
    ell(fig, "knopf", v(0, z), (0.052, 0.035, 0.052), "lack", srgb(h), nu=24, nv=16)
for s in (-1, 1):                     # Fliege
    U, F = sphere(36, 24)
    P = U * [0.125, 0.05, 0.085]; P[:, 2] *= 0.45 + 0.75 * np.abs(P[:, 0] + s * 0.125) / 0.25
    Part(fig, "fliege", P + v(s * 0.115, 1.135, 0.05), F, M["filz"], srgb(0x2f9e55))
ell(fig, "knoten", v(0, 1.135, 0.075), (0.045, 0.045, 0.05), "filz", srgb(0x268048), nu=24, nv=16)
zick = lambda u: 0.024 * np.sign(np.sin(u)) * np.abs(np.sin(u)) ** 0.7
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.32, 0, 1.02]); p1 = np.array([s * 0.68, 0, 0.90])
    an = arm_anim(n, p0, s)
    V, F = capsule(p0, p1, 0.155, 0.165, 40, 40); V[:, 1] *= 1.05
    Part(fig, "arm", V, F, teig, TEIG * 0.9 + DU * 0.1, anim=an)
    d = (p1 - p0) / np.linalg.norm(p1 - p0); e = np.array([-d[2], 0, d[0]])
    u = np.linspace(-1, 1, 70)
    pipe(fig, "zick", p1 - d * 0.03 + np.stack([e * a * 0.135 + d * b for a, b in zip(u, zick(u * 11))]) + np.stack([0 * u, -0.172 * np.sqrt(1 - 0.62 * u ** 2), 0 * u], 1), 0.016, "guss", GUSS, an, 10)
    b0, b1 = np.array([s * 0.21, 0, 0.48]), np.array([s * 0.27, 0, 0.19])
    V, F = capsule(b0, b1, 0.18, 0.185, 40, 40); V[:, 1] *= 0.98
    Part(fig, "bein", V, F, teig, TEIG * 0.9 + DU * 0.1)
    pipe(fig, "zick", np.stack([b1[0] - s * 0.01 + u * 0.155, -0.190 * np.sqrt(1 - 0.62 * u ** 2), 0.24 + zick(u * 11)], 1), 0.016, "guss", GUSS, nu=10)
U, F = sphere(10, 7)
N = 70
bits = Bits(fig, U, F, N, M["leucht"], [srgb(0xffffff) * 0.8])
g = np.random.default_rng(11)
bx, by, bp, bs = g.uniform(-1.15, 1.15, N), g.choice([-0.7, -0.45, 0.4], N), g.random(N), g.uniform(0.010, 0.024, N)
def fx(t, C):
    a = float(C("zucker", t)) if C.mode == "tap" else 0.0
    k = (bp + t / 2.4) % 1
    bits.set(np.stack([bx + 0.06 * np.sin(k * 9 + bx * 5), by, 2.65 - 2.6 * k], 1), bs * a * smooth(0, 0.06, k) * smooth(1, 0.92, k), 0 * k)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "lebkuchen", 2.8, 1.12)
