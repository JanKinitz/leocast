"""Glimmer: Einhorn. Tippen: schüttelt langsam die Mähne, das Horn leuchtet auf, ein Regenbogen wächst hinter ihm und verblasst."""
from kit import *
tap = {"open": [(0, 0), (0.6, 0.1), (1.2, 0.4), (1.5, 0.2), (3.4, 0)], "grin": [(0, 0), (1.2, 0.3), (2.6, 0.35), (3.4, 0)],
       "joy": [(0, 0), (1.65, 0), (1.9, 1), (2.6, 1), (2.85, 0), (3.4, 0)], "lid": [(0, 0), (0.25, 0.9), (0.85, 0.9), (1.1, 0), (3.4, 0)],
       "wide": [(0, 0), (1.05, 0), (1.3, 0.8), (1.7, 0), (3.4, 0)], "lookz": [(0, 0), (1.0, 0), (1.25, 0.25), (1.7, 0.1), (3.4, 0)],
       "htilt": [(0, 0), (0.25, 0.20), (0.52, -0.22), (0.80, 0.14), (1.05, 0), (1.9, 0.08), (2.5, -0.06), (3.4, 0)],
       "squash": [(0, 0), (0.25, -0.05), (0.9, 0), (1.25, 0.05), (1.7, 0), (2.2, -0.02), (3.4, 0)], "lean": SWAY(1.8, 2, 0.45, 0.05, 3.4),
       "horn": [(0, 0), (0.85, 0), (1.25, 1), (2.6, 1), (3.1, 0), (3.4, 0)], "bogen": [(0, 0), (1.05, 0), (1.95, 1), (3.4, 1)], "weg": [(0, 0), (2.45, 0), (3.15, 1), (3.4, 1)],
       "armL": [(0, 0), (1.2, 0.35), (1.7, 0.1), (3.4, 0)], "armR": [(0, 0), (1.2, 0.35), (1.7, 0.1), (3.4, 0)]}
C, fig = start(tap, {"htilt": [(0.06, 1, 0.1)]}, T=3.4)
W, SCH, ROSA = srgb(0xfffaf8), srgb(0xe6d9ea), srgb(0xffa9c6)
PAST = [0xff9ec4, 0xffc48a, 0xfff09a, 0xa6ecb8, 0x9ad4ff, 0xc9a8ff]
b = ell(fig, "bauch", (0, 0.02, 0.56), (0.50, 0.46, 0.50), "haut", SCH, nu=70, nv=50)
flausch(fig, b, 24000, 0.055, W, mat="sonnig", nclump=1400, comb=(0, 0, -0.4))
NK = np.array([0, 0, 1.0])
def kopf(P, tl, C, t):
    return turn(P, NK, "y", C("htilt", tl - 0.10 * np.clip((P[:, 2] - 1.5) / 0.8, 0, 1)))
fig.parent = kopf
U, F = sphere(120, 84)
V = U * [0.47, 0.42, 0.43]
sn = np.exp(-((U[:, 0] / 0.62) ** 2 + ((U[:, 2] + 0.42) / 0.36) ** 2)) * (U[:, 1] < 0) * -U[:, 1]
V[:, 1] -= 0.20 * sn; V += [0, -0.02, 1.36]
k = Part(fig, "kopf", V, F, M["haut"], SCH)
G = Gesicht(fig, k, 0.215, 1.44, 0.142, 0x8a4fd0, 0xf6e6f4, mz=1.13, mw=0.13, mh=0.13, off=0.045, brow=0xcaa6d8, boff=0.045)
def kc(R):
    m = (smooth(1.1, 0.8, np.hypot(R[:, 0] / 0.25, (R[:, 2] - 1.17) / 0.16)) * (R[:, 1] < 0))[:, None]
    return blush(R, W * (1 - 0.6 * m) + srgb(0xffd3df) * 0.6 * m, [(-.34, 1.24), (.34, 1.24)], 0.10)
flausch(fig, k, 32000, lambda R: Gesicht.frei(R, 0.042 + 0 * R[:, 0], 0.215, 1.44, 0.142), kc, mat="sonnig", nclump=2400, comb=(0, 0, -0.3), mask=G.mask(0.028))
for s in (-1, 1):
    ell(fig, "nuester", G.front(s * 0.075, 1.245, 0.036), (0.022, 0.012, 0.017), "haut", srgb(0xd98aa6))
    e = ell(fig, "ohr", (s * 0.33, 0.0, 1.80), (0.085, 0.05, 0.16), "haut", SCH, R=rot("y", s * 0.35))
    flausch(fig, e, 3500, 0.035, W, nclump=300, comb=(0, 0, 0.4))
    ell(fig, "ohrinnen", (s * 0.33, -0.045, 1.79), (0.045, 0.02, 0.105), "haut", ROSA, R=rot("y", s * 0.35))
# Horn: gedrehter Kegel, leuchtet auf
q = np.linspace(0, 1, 90); a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
rows = [np.stack([np.cos(a) * r, np.sin(a) * r, np.full(40, 1.72 + 0.56 * z)], 1) for z, r in ((z, None) for z in ())]
HV = []
for z in q:
    r = 0.095 * (1 - z) ** 0.85 + 0.008
    rr = r * (1 + 0.10 * np.sin(2 * a + z * 26))
    HV.append(np.stack([np.cos(a) * rr, -0.20 + np.sin(a) * rr - 0.06 * z, np.full(40, 1.72 + 0.56 * z)], 1))
HV = np.concatenate(HV)
mg = mat_basic("horn", rough=0.25, coat=0.6, emit=0.55)
riff = (0.5 + 0.5 * np.sin(2 * np.tile(a, 90) + np.repeat(q, 40) * 26))[:, None]
hc = srgb(0xffd76a) * (0.65 + 0.35 * riff)
horn = Part(fig, "horn", HV, grid_faces(40, 90, True), mg, hc)
def glanz(P, tl, C, t):
    f = 0.75 + 0.1 * math.sin(phase(C, t, 2)) + 1.1 * float(C("horn", t))
    horn.set_col(np.clip(hc * f + 0.25 * float(C("horn", t)), 0, 1.6))
    return P
horn.anim = glanz
# Mähne: pastellfarbene Lockenbälle vom Schopf bis zur Schulter
def wehen(P, tl, C, t):
    w = np.clip((1.85 - P[:, 2]) / 0.9, 0, 1)
    P = turn(P, np.array([0, 0, 1.85]), "y", np.clip(1.4 * (C("htilt", tl - 0.16) - C("htilt", tl)), -0.35, 0.35) + 0.03 * math.sin(phase(C, t, 1)), 0.3 + 0.7 * w)
    return P
locken = [(-0.12, -0.18, 1.80, .13, 0), (0.12, -0.16, 1.84, .14, 1), (-0.02, 0.05, 1.90, .16, 5), (0.30, 0.10, 1.76, .15, 2), (0.46, 0.12, 1.55, .16, 3), (0.52, 0.10, 1.31, .16, 4), (0.50, 0.06, 1.07, .15, 5), (0.44, 0.0, 0.86, .12, 0), (-0.28, 0.14, 1.80, .13, 4), (-0.44, 0.20, 1.52, .13, 5)]
for x, y, z, r, c in locken:
    h = ell(fig, "maehne", (x, y, z), (r, r * 0.9, r * 1.05), "haut", srgb(PAST[c]) * 0.7, wehen, nu=36, nv=24)
    flausch(fig, h, 4500, r * 0.95, srgb(PAST[c]), clump=0.85, nclump=70, comb=(0.25, 0, -0.7), npt=6, swing=0.05)
fig.parent = None
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.30, -0.28, 0.70]); p1 = np.array([s * 0.33, -0.50, 0.42])
    an = arm_anim(n, p0, s)
    a_ = pill(fig, "bein", p0, p1, 0.12, 0.105, "haut", SCH, an)
    flausch(fig, a_, 6000, 0.045, W, mat="sonnig", nclump=400, comb=(0, 0, -0.4))
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    pill(fig, "huf", p1 + d * 0.09, p1 + d * 0.13, 0.118, 0.125, "lack", srgb(0xd9a8f0), an)
    f = ell(fig, "fuss", (s * 0.36, -0.20, 0.14), (0.19, 0.30, 0.14), "haut", SCH)
    flausch(fig, f, 6000, lambda R: 0.045 * smooth(0, 0.06, R[:, 2]) * smooth(-0.44, -0.36, R[:, 1]), W, mat="sonnig", nclump=400, comb=(0, 0, -0.2))
    ell(fig, "huf", (s * 0.36, -0.42, 0.14), (0.145, 0.12, 0.135), "lack", srgb(0xd9a8f0))
for i, c in enumerate((0, 1, 3, 4, 5)):        # Schweif
    h = ell(fig, "schweif", (-0.52 - 0.05 * i, 0.28, 0.66 - 0.12 * i), (0.13, 0.12, 0.14), "haut", srgb(PAST[c]) * 0.7, lambda P, tl, C, t: turn(P, np.array([-0.4, 0.3, 0.7]), "y", 0.12 * math.sin(phase(C, t, 1))), nu=30, nv=20)
    flausch(fig, h, 3500, 0.12, srgb(PAST[c]), clump=0.85, nclump=60, comb=(-0.3, 0, -0.7), npt=5, swing=0.05)
# Regenbogen: wächst von links nach rechts und löst sich in derselben Richtung auf
n, nr = 70, 12
rm = mat_basic("bogen", rough=0.5, emit=0.55)
for i, h in enumerate((0xff7f9e, 0xffb066, 0xffe873, 0x8fe0a0, 0x7fc4ff, 0xb894ff)):
    R0 = 1.36 - 0.078 * i
    def band(P, tl, C, t, R0=R0):
        a, e = float(C("weg", t)), float(C("bogen", t))
        w = math.pi * (1 - (a + (max(e, a) - a) * np.linspace(0, 1, n)))
        p = np.stack([np.cos(w) * R0, np.full(n, 0.85), 0.72 + np.sin(w) * R0 * 1.18], 1)
        an = np.linspace(0, 2 * math.pi, nr, endpoint=False)
        rad = 0.041 * float(smooth(0.02, 0.07, max(e - a, 0)))
        nrm = np.stack([np.cos(w), 0 * w, np.sin(w)], 1)
        return (p[:, None] + rad * (np.cos(an)[None, :, None] * nrm[:, None] + np.sin(an)[None, :, None] * np.array([0, 1.0, 0]))).reshape(-1, 3)
    p = Part(fig, "bogen", np.zeros((n * nr, 3)), grid_faces(nr, n, True), rm, srgb(h), anim=band); p.free = True
if __name__ == "__main__":
    los(fig, C, "einhorn", 3.1, 1.32)
