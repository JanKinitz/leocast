"""Summsi: schwebt mit schwirrenden Flügeln. Tippen: fliegt einen Looping-Achter, trudelt, fängt sich und kichert."""
from kit import *
s_ = np.linspace(0, 1, 17)
bahn = lambda f: [(0, 0), (0.18, 0)] + [(0.18 + 1.32 * q, f(q)) for q in s_[1:]] + [(2.8, 0)]
tap = {**FACE(c=0.18, l=1.50, a=1.72, b=2.45, n=4), **ARMS(1.0, c=0.18, l=1.5, a=1.72, n=4, st=0.18),
       "dx": bahn(lambda q: 0.40 * math.sin(2 * math.pi * q) if 0 < q < 1 else 0.0),
       "jump": bahn(lambda q: 0.20 * math.sin(4 * math.pi * q) if 0 < q < 1 else 0.0),
       "roll": bahn(lambda q: 0.42 * math.sin(2 * math.pi * q + 0.6) * math.sin(math.pi * q)),
       "yaw": [(0, 0), (0.18, 0), (0.45, 0.5), (0.85, -0.6), (1.2, -0.4), (1.5, 0.15), (1.7, 0), (2.8, 0)],
       "squash": [(0, 0), (0.18, -0.14), (0.32, 0.08), (0.8, 0.02), (1.4, 0.04), (1.55, -0.10), (1.72, 0.04), (1.9, 0), (2.8, 0)],
       "lean": SWAY(1.72, 4, 0.18, 0.09)}
C, fig = start(tap, {"jump": [(0.06, 2, 0.2)], "dx": [(0.05, 1, 0.1)]}, rollh=1.1)
GELB, BRAUN = srgb(0xffc81e), srgb(0x54301a)
V, F = lathe([0.36, 0.40, 0.62, 0.95, 1.30, 1.58, 1.70], [0.004, 0.17, 0.44, 0.60, 0.57, 0.34, 0.004], 120, 100, 0.90)
b = Part(fig, "koerper", V, F, M["haut"], GELB * 0.6)
G = Gesicht(fig, b, 0.20, 1.27, 0.158, 0x6a3d14, 0xffc22a, mz=1.0, mw=0.17, mh=0.17, off=0.065, brow=0x54301a, boff=0.06)
def streifen(R):
    z = R[:, 2]
    k = np.maximum(smooth(0.80, 0.77, z) * smooth(0.61, 0.64, z), smooth(0.50, 0.47, z))
    hinten = smooth(-0.05, 0.10, R[:, 1]) * smooth(1.02, 1.05, z) * smooth(1.24, 1.21, z)
    k = np.maximum(k, hinten)[:, None]
    return blush(R, GELB * (1 - k) + BRAUN * 0.6 * k, [(-.37, 1.06), (.37, 1.06)], 0.11, 0xff6f80, 0.85)
flausch(fig, b, 46000, lambda R: Gesicht.frei(R, 0.075 + 0.05 * smooth(1.5, 1.68, R[:, 2]), 0.20, 1.27, 0.158), streifen, mat="sonnig", clump=0.45, nclump=2200, comb=lambda R: np.stack([R[:, 0] * 0.3, 0 * R[:, 0], -0.35 + 0 * R[:, 0]], 1), npt=5, radius=0.004, mask=G.mask(0.035))
V, F = lathe([0.0, 0.10, 0.26], [0.004, 0.035, 0.07], 24, 20)
Part(fig, "stachel", V + [0, 0, 0.20], F, M["lack"], BRAUN)
# Flügel: durchscheinend, schwirren
def fl(nt):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    c = attr(nt, "col")
    nt.links.new(c.outputs["Color"], p.inputs["Base Color"]); nt.links.new(c.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.18; p.inputs["Subsurface Weight"].default_value = 0.6; p.inputs["Roughness"].default_value = 0.15
    p.inputs["Coat Weight"].default_value = 1
    return p.outputs[0]
flm = material("fluegel", fl)
for s in (-1, 1):
    for L, B, a0, y in ((0.52, 0.27, 0.62, 0.30), (0.36, 0.20, -0.05, 0.36)):
        p0 = np.array([s * 0.28, y + 0.12, 1.18])
        U, F = sphere(60, 30)
        P = U * [L, 0.012, B] + [L * 0.92, 0, 0]
        ad = np.abs(np.sin(6 * np.arctan2(P[:, 2], P[:, 0] + 0.1))) ** 8
        col = srgb(0xdff1ff) * (1 - 0.35 * ad[:, None]) + srgb(0x8fb8e8) * 0.35 * ad[:, None]
        P = P @ rot("y", -a0).T * [s, 1, 1] + p0
        def schwirr(P, tl, C, t, s=s, p0=p0):
            n = 21 if C.mode == "idle" else 17
            w = phase(C, t, n)
            P = turn(P, p0, "z", s * (0.25 + 0.55 * math.sin(w)))
            return turn(P, p0, "y", -s * 0.16 * math.cos(w))
        Part(fig, "fluegel", P, F, flm, col, anim=schwirr)
    q = np.linspace(0, 1, 30)
    path = np.stack([s * (0.14 + 0.20 * q ** 1.4), -0.10 - 0.08 * q, 1.62 + 0.36 * np.sin(q * 1.7)], 1)
    def fuehler(P, tl, C, t, s=s):
        w = np.clip((P[:, 2] - 1.64) / 0.35, 0, 1)
        return turn(P, np.array([s * 0.14, -0.1, 1.64]), "y", 2.0 * (C("lean", tl - 0.12) - C("lean", tl)) + 0.7 * (C("roll", tl - 0.10) - C("roll", tl)) + 0.08 * math.sin(phase(C, t, 2)), w)
    pipe(fig, "fuehler", path, 0.022, "filz", BRAUN, fuehler)
    ell(fig, "knubbel", path[-1], 0.065, "vinyl", srgb(0xff9f1c), fuehler)
    n = "armR" if s > 0 else "armL"
    p0 = np.array([s * 0.50, -0.20, 0.90])
    an = arm_anim(n, p0, s, 0.3)
    pill(fig, "arm", p0, p0 + [s * 0.20, -0.14, -0.10], 0.055, 0.05, "filz", BRAUN, an)
    ell(fig, "hand", p0 + [s * 0.24, -0.17, -0.12], 0.075, "filz", BRAUN, an)
    pill(fig, "bein", (s * 0.18, -0.12, 0.46), (s * 0.22, -0.20, 0.26), 0.05, 0.045, "filz", BRAUN)
    ell(fig, "schuh", (s * 0.22, -0.25, 0.23), (0.075, 0.105, 0.06), "vinyl", srgb(0xff9f1c))
if __name__ == "__main__":
    los(fig, C, "biene", 2.9, 1.18)
