"""Spitzi: Buntstift. Tippen: malt langsam ein leuchtendes Herz in die Luft, schaut es an und lächelt."""
from kit import *
A, E = 0.45, 1.85
tap = {"open": [(0, 0), (0.6, 0.15), (1.8, 0.2), (2.1, 0.35), (2.4, 0.1), (3.4, 0)], "grin": [(0, 0), (0.6, -0.2), (1.9, 0.1), (2.8, 0.4), (3.4, 0)],
       "joy": [(0, 0), (2.15, 0), (2.38, 1), (2.8, 1), (3.0, 0), (3.4, 0)], "lid": [(0, 0), (0.3, 0.3), (0.5, 0.15), (1.8, 0.1), (3.4, 0)], "wide": [(0, 0), (1.85, 0), (2.05, 0.7), (2.3, 0), (3.4, 0)],
       "lookx": [(0, 0), (0.4, 0.45), (2.05, 0.45), (2.35, 0), (3.4, 0)], "lookz": [(0, 0), (0.4, 0.2), (1.0, 0.3), (1.5, 0.05), (1.9, 0.3), (2.35, 0), (3.4, 0)],
       "malen": [(0, 0), (A, 0), (E, 1), (3.4, 1)], "herz": [(0, 0), (2.0, 0), (2.25, 0.12), (2.45, 0), (2.75, 0.06), (3.05, -1), (3.4, -1)],
       "lean": [(0, 0), (0.2, 0.03), (0.45, 0.0), (1.9, 0.0), (2.3, -0.05), (2.7, 0.04), (3.4, 0)], "squash": [(0, 0), (0.25, -0.05), (0.45, 0), (1.9, 0), (2.1, 0.05), (2.35, -0.03), (2.6, 0), (3.4, 0)],
       "yaw": [(0, 0), (0.2, 0.08), (0.45, 0.0), (1.9, 0.0), (3.4, 0)], "arm": [(0, 0), (0.12, 0), (A - 0.05, 1), (E, 1), (2.25, 0), (3.4, 0)], "armL": [(0, 0), (0.5, 0.2), (2.0, 0.6), (2.6, 0.4), (3.4, 0)]}
C, fig = start(tap, T=3.4)
BLAU, HOLZ, SPITZE = srgb(0x2f8fe8), srgb(0xf3cf9c), srgb(0xff5f8f)
nu = 180
a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
sechs = lambda k: 1 + k * (np.cos(np.pi / 6) / np.cos((a + np.pi / 6) % (np.pi / 3) - np.pi / 6) - 0.955)
rows, col = [], []
for z, r, k, c in [(0.13, 0.05, 0, 0), (0.12, 0.36, .5, 0), (0.16, 0.40, .8, 0)] + [(z, 0.405, 0.8, 0) for z in np.linspace(0.22, 1.40, 60)]:
    rows.append((z + 0 * a, r * sechs(k))); col.append(np.tile(BLAU, (nu, 1)))
well = 1.42 + 0.045 * np.cos(6 * a + 0.0)                 # gewellter Übergang vom Lack zum Holz
rows.append((well, 0.405 * sechs(0.7))); col.append(np.tile(BLAU, (nu, 1)))
rows.append((well + 0.006, 0.40 * sechs(0.7))); col.append(np.tile(HOLZ, (nu, 1)))
for q in np.linspace(0.06, 1, 40):
    rows.append(((well + 0.01) * (1 - q) ** 2 + (1.47 + 0.62 * q) * (1 - (1 - q) ** 2), 0.40 * (1 - q) * (1 - (1 - q) * 0.0) + 0.018)); col.append(np.tile(HOLZ if q < 0.66 else SPITZE, (nu, 1)))
V = np.concatenate([np.stack([np.cos(a) * r, np.sin(a) * r * 0.95, z], 1) for z, r in rows])
b = Part(fig, "stift", V, grid_faces(nu, len(rows), True), M["lack"], blush(V, np.concatenate(col), [(-.27, 0.90), (.27, 0.90)], 0.09, 0xff8fb0, 0.75))
G = Gesicht(fig, b, 0.165, 1.12, 0.138, 0x2a5fb0, 0x5fabf0, mz=0.85, mw=0.15, mh=0.15, lidmat="lack", brow=0x1c4f94, off=0.012, yaw=0.05)
V, F = lathe([0.03, 0.05, 0.10, 0.15, 0.17], [0.30, 0.385, 0.40, 0.395, 0.36], 80, 24, 0.95)
Part(fig, "kappe", V, F, M["lack"], srgb(0xffc93c))
for s in (-1, 1):
    ell(fig, "schuh", (s * 0.19, -0.20, 0.075), (0.15, 0.23, 0.08), "vinyl", srgb(0xffc93c), nu=40, nv=26)
p0 = np.array([-0.40, -0.08, 0.80]); an = arm_anim("armL", p0, -1, 0.3)
pill(fig, "arm", p0, p0 + [-0.20, -0.10, -0.14], 0.052, 0.05, "vinyl", srgb(0x2478cc), an); ell(fig, "hand", p0 + [-0.25, -0.12, -0.17], 0.085, "vinyl", srgb(0xfffaf2), an, nu=30, nv=20)
# Herz rechts oben; Hand und kleiner Stift folgen der Linie
HC = np.array([0.92, -0.35, 1.62])
def herzpunkt(u):
    w = 2 * math.pi * np.asarray(u, float)
    return HC + np.stack([16 * np.sin(w) ** 3, 0 * w, 13 * np.cos(w) - 5 * np.cos(2 * w) - 2 * np.cos(3 * w) - np.cos(4 * w)], -1) / 17 * 0.36
ruhe = np.array([0.66, -0.22, 0.60])
def handpos(C, t):
    f = float(C("arm", t))
    ziel = herzpunkt(np.clip(float(C("malen", t)), 0, 1)) + [0.05, 0.05, -0.19]
    return ruhe + (ziel - ruhe) * f + [0, 0, 0.015 * math.sin(phase(C, t, 2))]
S0 = np.array([0.38, -0.08, 0.82])
def armr(P, tl, C, t):
    h = handpos(C, t); u = np.linspace(0, 1, 24)
    m = (S0 + h) / 2 + [0.06, 0, -0.10 + 0.05 * float(C("arm", t))]
    p = ((1 - u) ** 2)[:, None] * S0 + (2 * u * (1 - u))[:, None] * m + (u ** 2)[:, None] * h
    return tube(p, 0.05, 14)[0]
V, F = tube(np.stack([np.linspace(0, 1, 24)] + [np.zeros(24)] * 2, 1), 0.05, 14)
Part(fig, "armr", V, F, M["vinyl"], srgb(0x2478cc), anim=armr)
mit = lambda P, tl, C, t: P + handpos(C, t)
ell(fig, "handr", (0, 0, 0), 0.085, "vinyl", srgb(0xfffaf2), mit, nu=30, nv=20)
R_ = rot("y", -0.25)
V, F = lathe([-0.14, -0.13, 0.10, 0.19], [0.004, 0.028, 0.028, 0.004], 20, 24)
Part(fig, "stiftchen", V @ R_.T + [0, -0.07, 0.0], F, M["lack"], np.where((V[:, 2] > 0.12)[:, None], SPITZE, srgb(0xffc93c)), anim=mit)
n, nr = 110, 12
def linie(P, tl, C, t):
    e = float(np.clip(C("malen", t), 0, 1)); h = float(C("herz", t))
    gr = 1 + h if h > -0.5 or True else 1
    p = herzpunkt(np.linspace(0, e, n) if e > 0.002 else np.linspace(0, 0.002, n))
    p = HC + (p - HC) * max(0.001, 1 + h) + [0, 0, 0.12 * max(0, -h)]
    r = 0.034 * smooth(0.0, 0.03, e) * max(0.0, 1 + min(h, 0))
    return tube(p, np.full(n, max(float(r), 1e-4)), nr)[0]
V, F = tube(herzpunkt(np.linspace(0, 1, n)), 0.03, nr)
hm = mat_basic("herz", rough=0.35, coat=0.3, emit=0.8)
p = Part(fig, "herz", V, F, hm, srgb(0xff5f8f), anim=linie); p.free = True
SV, SF = star_shape(5, 0.5, 0.35)
N = 8
bits = Bits(fig, SV, SF, N, M["leucht"], [srgb(0xffe88a), srgb(0xffc0d6)])
w = 2 * math.pi * np.arange(N) / N
def fx(t, C):
    k = np.clip((t - 1.95 - 0.03 * np.arange(N)) / 0.85, 0, 1) if C.mode == "tap" else np.zeros(N)
    d = 0.42 + 0.14 * k
    bits.set(HC + np.stack([np.cos(w) * d, 0 * w, np.sin(w) * d], 1), 0.042 * np.sin(np.pi * k), k * 1.5 + w)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "buntstift", 2.85, 1.17)
