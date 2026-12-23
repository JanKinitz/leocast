"""Pünktchen: Marienkäfer. Tippen: klappt die Deckflügel auf, brummt eine kleine Runde, landet und klappt sie wieder zu."""
from kit import *
s_ = np.linspace(0, 1, 13)
bahn = lambda f: [(0, 0), (0.55, 0)] + [(0.55 + 1.5 * q, f(q)) for q in s_[1:-1]] + [(2.05, 0), (3.3, 0)]
tap = {"open": [(0, 0), (0.5, 0.1), (0.9, 0.5), (1.8, 0.4), (2.15, 0.1), (3.3, 0)], "grin": [(0, 0), (0.9, 0.2), (2.7, 0.4), (3.3, 0)],
       "joy": [(0, 0), (2.15, 0), (2.38, 1), (2.8, 1), (3.0, 0), (3.3, 0)], "lid": [(0, 0), (0.3, 0.5), (0.55, 0), (2.02, 0), (2.10, 0.5), (2.22, 0), (3.3, 0)],
       "wide": [(0, 0), (0.55, 0), (0.85, 0.8), (1.8, 0.4), (2.1, 0), (3.3, 0)],
       "auf": [(0, 0), (0.18, 0), (0.50, 1), (2.10, 1), (2.45, 0), (3.3, 0)],
       "dx": bahn(lambda q: 0.24 * math.sin(2 * math.pi * q)), "jump": bahn(lambda q: 0.30 * math.sin(math.pi * q) ** 0.8), "roll": bahn(lambda q: 0.16 * math.cos(2 * math.pi * q) * math.sin(math.pi * q)),
       "squash": [(0, 0), (0.4, -0.10), (0.65, 0.05), (1.9, 0.03), (2.12, -0.11), (2.32, 0.03), (2.5, 0), (3.3, 0)], "lean": SWAY(2.4, 1, 0.35, 0.05, 3.3), "yaw": [(0, 0), (0.8, 0.3), (1.4, -0.35), (2.0, 0), (3.3, 0)],
       "armL": [(0, 0), (0.4, -0.2), (0.8, 0.9), (1.8, 0.8), (2.2, 0), (3.3, 0)], "armR": [(0, 0), (0.4, -0.2), (0.8, 0.9), (1.8, 0.8), (2.2, 0), (3.3, 0)]}
C, fig = start(tap, T=3.3, rollh=0.9)
SW, ROT, HAUT = srgb(0x2c2433), srgb(0xee2f36), srgb(0xffd7b5)
ell(fig, "bauch", (0, 0.02, 0.62), (0.46, 0.42, 0.46), "vinyl", lambda V: np.where((np.sin(V[:, 2] * 26) > 0.85)[:, None], srgb(0x4a3d55), srgb(0x3a3044)), nu=80, nv=60)
def kc(V):
    x, z = V[:, 0], V[:, 2]
    d = np.minimum(np.hypot((x - 0.17) / 0.26, (z - 1.29) / 0.25), np.hypot((x + 0.17) / 0.26, (z - 1.29) / 0.25)); d = np.minimum(d, np.hypot(x / 0.36, (z - 1.12) / 0.24))
    m = (smooth(1.03, 0.98, d) * (V[:, 1] < 0))[:, None]
    return blush(V, SW * (1 - m) + HAUT * m, [(-.31, 1.10), (.31, 1.10)], 0.10)
k = ell(fig, "kopf", (0, -0.06, 1.22), (0.47, 0.41, 0.41), "vinyl", kc, nu=170, nv=120)
G = Gesicht(fig, k, 0.175, 1.29, 0.138, 0x3f8f4a, 0xffc79d, mz=1.045, mw=0.14, mh=0.14, lidmat="vinyl", brow=0x6a4a4a)
q = np.linspace(0, 1, 30)
for s, n in ((-1, "armL"), (1, "armR")):
    def f(P, tl, C, t, s=s):
        w = np.clip((P[:, 2] - 1.58) / 0.35, 0, 1)
        return turn(P, np.array([s * 0.14, -0.05, 1.58]), "y", 0.07 * math.sin(phase(C, t, 2) + s) + 0.6 * np.clip(C("roll", tl - 0.1) - C("roll", tl), -0.4, 0.4), w)
    p = np.stack([s * (0.14 + 0.20 * q ** 1.3), -0.05 - 0.05 * q, 1.57 + 0.33 * np.sin(q * 1.8)], 1)
    pipe(fig, "fuehler", p, 0.02, "vinyl", SW, f)
    ell(fig, "knubbel", p[-1], 0.06, "lack", ROT, f, nu=24, nv=16)
    # Deckflügel: halbe Kuppel mit Punkten, klappt nach außen auf
    nu, nv = 90, 70
    a = np.linspace(0, math.pi, nu); th = np.linspace(0.02, math.pi - 0.02, nv)
    A, T = np.meshgrid(a, th)
    U = np.stack([s * np.sin(T) * np.sin(A), -np.cos(A) * np.sin(T), np.cos(T)], -1).reshape(-1, 3)
    # Kuppel reicht vorn bis knapp neben den Bauch
    fr = np.clip((-U[:, 1]) , 0, 1)
    P = U * [0.66, 0.60, 0.62] + [s * 0.012, 0.13, 0.70]
    keep = P[:, 1] > -0.24
    P[:, 1] = np.maximum(P[:, 1], -0.24)
    P[:, :1] = np.where(keep[:, None], P[:, :1], P[:, :1])
    c = np.array(np.broadcast_to(ROT, P.shape), float)
    for x, y, z, r in ((0.60, 0.05, 0.86, .115), (0.52, 0.0, 0.46, .10), (0.36, 0.5, 0.95, .12), (0.40, 0.5, 0.50, .12), (0.45, 0.1, 1.13, .09)):
        d = np.linalg.norm((P - [s * x, y + 0.0, z]) * [1, 0.7, 1], axis=1)
        m = smooth(r * 1.05, r * 0.95, d)[:, None]
        c = c * (1 - m) + SW * m
    G_ = np.array([s * 0.10, 0.30, 1.20])
    def klapp(P, tl, C, t, s=s, G_=G_):
        f = C("auf", tl)
        P = turn(P, G_, "y", -s * 0.95 * f)
        return turn(P, G_, "x", 0.25 * f)
    inner = P.copy(); m0 = P.mean(0)
    Part(fig, "deckfluegel", P, grid_faces(nu, nv), M["lack"], c, anim=klapp)
    # zarte Flügel darunter
    p0 = np.array([s * 0.12, 0.34, 1.05])
    U, F = sphere(50, 26)
    W_ = (U * [0.40, 0.010, 0.17] + [0.38, 0, 0]) @ rot("y", -0.25).T * [s, 1, 1] + p0
    def schwirr(P, tl, C, t, s=s, p0=p0):
        f = max(0.0, float(C("auf", t)))
        P = p0 + (P - p0) * (0.02 + 0.98 * f)
        return turn(P, p0, "y", -s * f * 0.30 * math.sin(phase(C, t, 23)))
    fm = mat_basic("fluegel", rough=0.2, coat=0.8, sss=0.6, emit=0.12)
    Part(fig, "fluegel", W_, F, fm, srgb(0xe6f2ff), anim=schwirr)
    p0 = np.array([s * 0.38, -0.26, 0.80])
    an = arm_anim(n, p0, s, 0.25)
    pill(fig, "arm", p0, p0 + [s * 0.17, -0.12, -0.10], 0.06, 0.055, "vinyl", SW, an)
    ell(fig, "hand", p0 + [s * 0.21, -0.15, -0.12], 0.078, "vinyl", HAUT, an, nu=30, nv=20)
    pill(fig, "bein", (s * 0.20, -0.05, 0.26), (s * 0.22, -0.10, 0.12), 0.075, 0.07, "vinyl", SW)
    ell(fig, "schuh", (s * 0.23, -0.18, 0.075), (0.11, 0.16, 0.075), "lack", ROT, nu=36, nv=24)
if __name__ == "__main__":
    los(fig, C, "kaefer", 2.75, 1.10)
