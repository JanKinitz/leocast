"""Schnecki: Tippen: zieht sich ins Haus zurück, im Fensterchen geht das Licht an, dann schaut sie wieder heraus."""
from kit import *
tap = {"open": [(0, 0), (0.25, 0.15), (0.45, 0), (2.25, 0), (2.5, 0.3), (2.9, 0.1), (3.5, 0)], "grin": [(0, 0), (2.3, 0), (2.6, 0.4), (3.1, 0.3), (3.5, 0)],
       "lid": [(0, 0), (0.3, 0.7), (0.5, 1), (2.0, 1), (2.35, 0.1), (3.5, 0)], "wide": [(0, 0), (2.2, 0), (2.5, 0.6), (3.0, 0), (3.5, 0)],
       "rein": [(0, 0), (0.25, 0.05), (0.80, 0.97), (0.95, 1.0), (1.75, 1.0), (2.0, 0.85), (2.4, 0.02), (2.55, -0.05), (2.75, 0.0), (3.5, 0)],
       "licht": [(0, 0), (0.95, 0), (1.15, 1), (1.3, 0.85), (1.45, 1), (2.6, 1), (3.1, 0), (3.5, 0)],
       "haus": [(0, 0), (0.75, 0), (0.90, -0.05), (1.05, 0.03), (1.25, 0), (1.55, 0.025), (1.85, -0.02), (2.2, 0), (3.5, 0)],
       "squash": [(0, 0), (0.8, 0), (0.95, -0.05), (1.15, 0.02), (1.4, 0), (2.5, 0.03), (2.8, 0), (3.5, 0)]}
C, fig = start(tap, {"lean": [(0.03, 1, 0)], "yaw": [(0.05, 1, 0)], "squash": [(0.015, 2, 0)]}, T=3.5)
HAUT, HE = srgb(0xffc9a0), srgb(0xffe6cb)
TUER = np.array([0.02, 0.0, 0.42])
def rein(P, tl, C, t):
    k = C("rein", tl)
    s = np.clip(1 - k, 0.02, 1.1)[:, None]
    return TUER + (P - TUER) * s
fig.parent = rein
# Hals und Kopf links, Kriechsohle
q = np.linspace(0, 1, 40)
hals = np.stack([0.10 - 0.56 * np.sin(q * 1.5), -0.10 - 0.06 * q, 0.22 + 0.72 * q ** 1.5], 1)
pipe(fig, "hals", hals, 0.21 + 0.07 * q, "weich", HAUT, nu=32)
k = ell(fig, "kopf", (-0.48, -0.14, 1.10), (0.42, 0.37, 0.38), "weich", lambda V: blush(V, HAUT * 0.6 + HE * 0.4, [(-.76, 1.00), (-.20, 1.00)], 0.095), nu=100, nv=70)
G = Gesicht(fig, k, 0.165, 1.17, 0.13, 0x4a8f3a, 0xffcda6, mz=0.945, mw=0.115, mh=0.13, cx=-0.48, lidmat="weich", brow=0xd08a5a)
for s in (-1, 1):
    p = np.stack([-0.48 + s * (0.13 + 0.12 * q), -0.12 + 0 * q, 1.42 + 0.34 * q], 1)
    def f(P, tl, C, t, s=s):
        w = np.clip((P[:, 2] - 1.42) / 0.35, 0, 1)
        return turn(P, np.array([-0.48 + s * 0.13, -0.12, 1.42]), "y", 0.12 * math.sin(phase(C, t, 2) + s), w)
    pipe(fig, "fuehler", p, 0.032 - 0.010 * q, "weich", HAUT, f)
    ell(fig, "knubbel", p[-1], 0.058, "vinyl", srgb(0xff9f7a), f)
fig.parent = None
def sohle(P, tl, C, t):
    k = C("rein", tl)
    x = np.where(P[:, 0] < 0.3, 0.3 + (P[:, 0] - 0.3) * np.clip(1 - 0.62 * k, 0, 1.1), P[:, 0])
    return np.stack([x, P[:, 1], P[:, 2] * (1 + 0.10 * np.sin(8 * P[:, 0] - phase(C, t, 2)) * (P[:, 2] > 0.1))], 1)
V, F = tube(np.stack([-0.72 + 1.85 * q, 0 * q, 0.10 - 0.05 * q ** 3], 1), 0.20 * np.sin(np.pi * np.clip(q, 0.0, 1.0) ** 0.8) ** 0.55 + 0.006, 30)
V[:, 2] = np.maximum(V[:, 2], 0.01)
Part(fig, "sohle", V, F, M["weich"], HAUT * 0.7 + HE * 0.3, anim=sohle)
# Haus: Spirale aus einem dicker werdenden Schlauch
HC = np.array([0.34, 0.06, 0.86])
def haus(P, tl, C, t):
    return turn(P, np.array([0.34, 0, 0.25]), "y", C("haus", tl))
w = np.linspace(0, 2 * math.pi * 2.6, 260)
u = w / w[-1]
rr = 0.055 + 0.42 * u ** 1.15
wi = -w + 2 * math.pi * 2.6 + 2.6
sp = np.stack([HC[0] + rr * np.cos(wi), HC[1] - 0.24 * (1 - u) ** 1.3, HC[2] + rr * np.sin(wi)], 1)
rad = 0.035 + 0.215 * u ** 1.1
V, F = tube(sp, rad * np.minimum(1, (1.02 - u) * 60) ** 0.5, 40)
uu = np.repeat(u, 40)[:, None]
st = (0.5 + 0.5 * np.sin(np.repeat(w, 40) * 5))[:, None]
c1 = srgb(0xff9fb8) * (1 - uu) + srgb(0xb48cf0) * uu
Part(fig, "haus", V, F, M["lack"], c1 * (0.80 + 0.2 * st) + 0.10 * st * srgb(0xfff0c0), anim=haus)
ell(fig, "fuellung", HC + [0, 0.05, 0], (0.52, 0.24, 0.52), "lack", srgb(0x9a74d8), haus)
# Fensterchen mit Licht
fc = np.array([0.46, -0.335, 0.60])
al = np.linspace(0, 2 * math.pi, 61)
kreis = lambda r, y=0: fc + np.stack([r * np.cos(al), 0 * al + y, r * np.sin(al)], 1)
pipe(fig, "rahmen", kreis(0.125), 0.028, "vinyl", srgb(0xfff4dc), haus, caps=False)
scheibe = ell(fig, "scheibe", fc + [0, 0.015, 0], (0.12, 0.02, 0.12), "leucht", srgb(0x2a2450))
def licht(P, tl, C, t):
    f = max(0, float(C("licht", t)))
    scheibe.set_col(srgb(0x3a3270) * (1 - f) + srgb(0xffd25a) * 1.25 * f)
    return haus(P, tl, C, t)
scheibe.anim = licht
pill(fig, "sprosse", fc + [-0.11, -0.012, 0], fc + [0.11, -0.012, 0], 0.011, 0.011, "vinyl", srgb(0xfff4dc), haus, 10)
pill(fig, "sprosse", fc + [0, -0.012, -0.11], fc + [0, -0.012, 0.11], 0.011, 0.011, "vinyl", srgb(0xfff4dc), haus, 10)
# Schornstein mit Rauchherzchen-Wölkchen, solange Licht brennt
def kamin(P, tl, C, t): return haus(P, tl, C, t)
V, F = lathe([1.42, 1.45, 1.62, 1.64, 1.70], [0.075, 0.075, 0.07, 0.095, 0.09], 30, 24)
Part(fig, "kamin", V + [0.56, 0.05, -0.17], F, M["vinyl"], srgb(0xe8785a), anim=kamin)
U, F = sphere(20, 14)
N = 5
bits = Bits(fig, U, F, N, M["weich"], [srgb(0xeef0ff)])
def fx(t, C):
    k = np.clip((t - 1.15 - 0.28 * np.arange(N)) / 1.1, 0, 1) if C.mode == "tap" else np.zeros(N)
    bits.set(np.stack([0.56 + 0.12 * np.sin(k * 5 + np.arange(N)), 0.05 + 0 * k, 1.56 + 0.66 * k], 1), 0.085 * np.sin(np.pi * k) ** 0.8, k)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "schnecke", 2.75, 1.10)
