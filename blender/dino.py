"""Rexi: Tippen: stampft links und rechts, brüllt mit erhobenen Ärmchen, erschrickt über sich selbst und lacht."""
from kit import *
tap = {"open": [(0, 0), (0.66, 0.05), (0.80, 1.35), (1.0, 1.15), (1.2, 1.35), (1.42, 1.1), (1.55, 0.05), (1.75, 0.25)] + [(1.88 + 0.1 * i, 0.95 if i % 2 == 0 else 0.6) for i in range(7)] + [(2.7, 0.05), (3.0, 0)],
       "grin": [(0, 0), (0.7, 0), (0.85, 0.35), (1.4, 0.35), (1.6, -0.4), (1.9, 0.4), (2.5, 0.4), (3.0, 0)],
       "joy": [(0, 0), (1.78, 0), (1.92, 1), (2.52, 1), (2.68, 0), (3.0, 0)],
       "lid": [(0, 0), (0.70, 0.1), (0.82, 0.42), (1.40, 0.42), (1.52, 0), (3.0, 0)],
       "wide": [(0, 0), (1.46, 0), (1.58, 1.2), (1.75, 1), (1.88, 0), (3.0, 0)],
       "roll": [(0, 0), (0.14, 0.13), (0.26, 0.10), (0.32, 0), (0.46, -0.13), (0.58, -0.10), (0.64, 0), (3.0, 0)],
       "squash": [(0, 0), (0.14, 0.05), (0.33, -0.12), (0.46, 0.05), (0.66, -0.17), (0.84, 0.12), (1.38, 0.10), (1.55, -0.10), (1.72, 0.03), (1.9, 0), (3.0, 0)],
       "nod": [(0, 0), (0.66, 0.15), (0.84, -0.22), (1.38, -0.2), (1.58, 0.05), (2.0, 0), (3.0, 0)],
       "dx": [(0, 0), (0.80, 0)] + [(0.84 + 0.045 * i, 0.014 * (-1) ** i) for i in range(12)] + [(1.42, 0), (3.0, 0)],
       "lean": SWAY(1.92, 3, 0.2, 0.09, 3.0),
       "armL": [(0, 0), (0.64, -0.3), (0.84, 1.3), (1.38, 1.2), (1.58, -0.5), (1.78, -0.4), (1.95, 0.5), (2.4, 0.4), (3.0, 0)],
       "armR": [(0, 0), (0.64, -0.3), (0.84, 1.3), (1.38, 1.2), (1.58, -0.5), (1.78, -0.4), (1.95, 0.5), (2.4, 0.4), (3.0, 0)]}
C, fig = start(tap, T=3.0, rollh=0.0)
GR, HE, OR = srgb(0x43b864), srgb(0xe6f5b0), srgb(0xff9a2e)
def haut(V):
    bauch = smooth(1.05, 0.9, np.hypot(V[:, 0] / 0.36, (V[:, 2] - 0.52) / 0.40)) * (V[:, 1] < 0)
    fl = np.sin(V[:, 0] * 8 + 1) * np.sin(V[:, 1] * 7) * np.sin(V[:, 2] * 8 + 2)
    k = (smooth(0.35, 0.45, fl) * 0.55)[:, None]
    c = GR * (1 - k) + srgb(0x1f8a5c) * k
    return c * (1 - bauch[:, None]) + HE * bauch[:, None]
V, F = lathe([0.10, 0.12, 0.30, 0.55, 0.80, 1.0, 1.15], [0.004, 0.36, 0.56, 0.58, 0.47, 0.34, 0.20], 110, 80, 0.88)
Part(fig, "koerper", V, F, M["vinyl"], haut(V))
U, F = sphere(130, 90)
V = U * [0.56, 0.47, 0.44]
sn = np.exp(-((U[:, 0] / 0.75) ** 2 + ((U[:, 2] + 0.35) / 0.42) ** 2)) * (U[:, 1] < 0) * -U[:, 1]
V[:, 1] -= 0.27 * sn; V[:, 0] *= 1 + 0.10 * np.clip(-U[:, 2], 0, 1)
V += [0, 0, 1.40]
fl = np.sin(V[:, 0] * 8) * np.sin(V[:, 1] * 7 + 1) * np.sin(V[:, 2] * 8)
k = (smooth(0.35, 0.45, fl) * 0.55 * (V[:, 1] > -0.2))[:, None]
kopf = Part(fig, "kopf", V, F, M["vinyl"], blush(V, GR * (1 - k) + srgb(0x1f8a5c) * k, [(-.42, 1.27), (.42, 1.27)], 0.13))
G = Gesicht(fig, kopf, 0.225, 1.53, 0.155, 0xc07a18, 0x52c472, mz=1.225, mw=0.27, mh=0.20, lidmat="vinyl", brow=0x1f7a4c, off=0.012, teeth=0, curve=0.36)
for s in (-1, 1):
    ell(fig, "nuester", G.front(s * 0.085, 1.385, -0.004), (0.026, 0.014, 0.020), "vinyl", srgb(0x17603f))
    # zwei Eckzähnchen, die oben am Mund sitzen
    c = G.front(s * 0.155, 1.235, 0.012)
    V, F = lathe([0.03, 0.01, -0.05, -0.085], [0.004, 0.036, 0.022, 0.003], 20, 14)
    Part(fig, "zahn", V + c, [f[::-1] for f in F], M["lack"], srgb(0xfffbea))
    n = "armR" if s > 0 else "armL"
    p0 = np.array([s * 0.44, -0.24, 0.84])
    an = arm_anim(n, p0, s, 0.3)
    pill(fig, "arm", p0, p0 + [s * 0.16, -0.16, -0.06], 0.085, 0.07, "vinyl", GR, an)
    for i in (-1, 0, 1):
        ell(fig, "kralle", p0 + [s * 0.23 + 0.0 * i, -0.21, -0.07 + 0.045 * i], (0.034, 0.03, 0.02), "lack", srgb(0xfff3cf), an, 16, 10)
    ell(fig, "bein", (s * 0.40, -0.02, 0.26), (0.24, 0.27, 0.25), "vinyl", GR)
    ell(fig, "fuss", (s * 0.40, -0.24, 0.10), (0.20, 0.28, 0.105), "vinyl", GR)
    for i in (-1, 0, 1):
        ell(fig, "kralle", (s * 0.40 + 0.11 * i, -0.49 + 0.03 * abs(i), 0.07), (0.042, 0.055, 0.042), "lack", srgb(0xfff3cf), None, 18, 12)
# Schwanz mit Nachschwingen
q = np.linspace(0, 1, 50)
pf = np.stack([0.30 + 0.72 * q, 0.40 + 0.28 * np.sin(q * 2.4), 0.30 - 0.10 * np.sin(q * 3) + 0.42 * q ** 2.6], 1)
def wedel(P, tl, C, t):
    w = np.clip((P[:, 0] - 0.35) / 0.7, 0, 1)
    P = turn(P, np.array([0.3, 0.4, 0.3]), "z", 0.22 * np.sin(phase(C, t, 2) - 1.5 * w) * w)
    return P + np.stack([0 * w, 0 * w, 0.10 * w * np.sin(phase(C, t, 2) - 1.2 * w)], 1)
pipe(fig, "schwanz", pf, 0.27 * (1 - q) ** 0.85 + 0.03, "vinyl", GR, wedel, 28)
def zacke(c, h, R, an=None):
    V, F = lathe([-0.3, 0.1, 0.6, 1.0], [0.55, 0.50, 0.27, 0.03], 24, 18)
    Part(fig, "zacke", (V * [0.42 * h, 0.7 * h, h]) @ R.T + c, F, M["vinyl"], OR, anim=an)
for a, h in ((-0.75, 0.19), (-0.1, 0.24), (0.5, 0.24), (1.05, 0.2)):          # Kamm über den Kopf
    zacke(np.array([0, 0.46 * math.sin(a), 1.40 + 0.43 * math.cos(a)]), h, rot("x", -a))
for i, h in ((14, 0.17), (24, 0.15), (33, 0.12), (41, 0.09)):
    zacke(pf[i] + [0, 0, 0.24 * (1 - q[i]) ** 0.85 + 0.01], h, rot("y", 0.2 - 0.5 * q[i]) @ rot("z", 1.4), wedel)
if __name__ == "__main__":
    los(fig, C, "dino", 2.95, 1.2)
