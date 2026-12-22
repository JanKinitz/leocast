"""Pieks: Tippen: wirft den Apfel hoch, rollt sich einmal um sich selbst, fängt den Apfel und kichert mit gesträubten Stacheln."""
from kit import *
tap = {**FACE(c=0.26, l=1.18, a=1.45, b=2.4), **ARMS(1.0, c=0.26, l=1.18, a=1.45, n=4, st=0.23),
       "squash": [(0, 0), (0.24, -0.22), (0.40, 0.06), (0.7, 0), (1.1, 0.03), (1.22, -0.20), (1.38, 0.09), (1.54, -0.04), (1.7, 0), (2.8, 0)],
       "jump": [(0, 0), (0.28, 0), (0.5, 0.20), (0.72, 0.28), (0.95, 0.20), (1.18, 0), (2.8, 0)],
       "roll": [(0, 0), (0.28, 0), (0.42, 0.7), (1.05, 5.7), (1.18, 6.283), (2.8, 6.283)],
       "dx": [(0, 0), (0.28, 0), (0.48, -0.18), (0.92, 0.18), (1.18, 0), (2.8, 0)],
       "apfel": [(0, 0), (0.24, 0), (0.46, 0.55), (0.72, 0.80), (0.98, 0.55), (1.24, 0), (1.32, 0.05), (1.42, 0), (2.8, 0)],
       "stachel": [(0, 0), (0.3, 0.5), (1.1, 0.7), (1.3, 1), (2.4, 0.8), (2.8, 0)],
       "lean": SWAY(1.45, 4, 0.23, 0.10)}
C, fig = start(tap, rollh=0.66)
CREME, BRAUN = srgb(0xffe2bd), srgb(0x7a4a2a)
S, ZC = np.array([0.72, 0.64, 0.62]), 0.66
U, F = sphere(120, 80)
sn = np.exp(-((U[:, 0] / 0.42) ** 2 + ((U[:, 2] + 0.10) / 0.34) ** 2)) * (U[:, 1] < 0)
V = U * S; V[:, 1] -= 0.19 * sn; V += [0, 0, ZC]
def innen(R):          # 0 im Gesicht/Bauch, 1 in den Stacheln
    d = np.hypot(R[:, 0] / 0.50, (R[:, 2] - 0.58) / 0.45)
    zack = 0.05 * np.abs(np.sin(6 * np.arctan2(R[:, 0], R[:, 2] - 0.58)))
    return np.where(R[:, 1] < 0, smooth(0.93, 1.0, d - zack), 1.0)
b = Part(fig, "koerper", V, F, M["haut"], CREME * 0.8 * (1 - innen(V)[:, None]) + BRAUN * 0.5 * innen(V)[:, None])
G = Gesicht(fig, b, 0.205, 0.80, 0.138, 0x5a3416, 0xffdcb0, mz=0.485, mw=0.16, mh=0.15, off=0.05, brow=0x7a4a2a, boff=0.045)
flausch(fig, b, 30000, lambda R: Gesicht.frei(R, 0.05 * (1 - innen(R)), 0.205, 0.80, 0.138), lambda R: blush(R, CREME, [(-.32, .60), (.32, .60)], 0.10), clump=0.4, nclump=1500, comb=(0, 0, -0.35), mask=G.mask(0.03))
flausch(fig, b, 16000, lambda R: 0.10 * innen(R), BRAUN * 0.8, mat="fell", nclump=900)
# Stacheln: steif, dick, mit hellen Spitzen; stellen sich beim Lachen auf
def st_mat(nt):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    info = nt.nodes.new("ShaderNodeHairInfo")
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = 0.0, 1.0
    e[0].color, e[1].color = (*srgb(0x3d2212), 1), (*srgb(0xfff0cf), 1)
    for pos, c in ((0.45, 0x7a4524), (0.72, 0xc98a4e)):
        x = e.new(pos); x.color = (*srgb(c), 1)
    nt.links.new(info.outputs["Intercept"], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.35
    return p.outputs[0]
M["stachel"] = material("stachel", st_mat)
flausch(fig, b, 4200, lambda R: 0.27 * innen(R) * smooth(0.10, 0.35, R[:, 2]), BRAUN, mat="stachel", clump=0.0, radius=0.013, swing=0.02, npt=5,
        comb=lambda R: np.stack([0 * R[:, 0], 0.35 + 0 * R[:, 0], 0.15 + 0 * R[:, 0]], 1), mask=lambda R, t, C: np.full(len(R), 1 + 0.22 * float(C("stachel", t))))
ell(fig, "nase", G.front(0, 0.655, 0.055), (0.085, 0.07, 0.068), "lack", srgb(0x1d1216))
for s, n in ((-1, "armL"), (1, "armR")):
    o = ell(fig, "ohr", (s * 0.40, -0.40, 1.00), (0.105, 0.05, 0.11), "haut", srgb(0xd99c6a), R=rot("y", s * 0.4))
    ell(fig, "ohrinnen", (s * 0.40, -0.435, 0.995), (0.065, 0.03, 0.07), "haut", srgb(0xffb0a0), R=rot("y", s * 0.4))
    p0 = np.array([s * 0.44, -0.44, 0.48])
    an = arm_anim(n, p0, s, 0.25)
    a_ = pill(fig, "arm", p0, p0 + [s * 0.12, -0.14, -0.05], 0.07, 0.075, "haut", CREME * 0.85, an)
    flausch(fig, a_, 2500, 0.03, CREME, nclump=200)
    f = ell(fig, "fuss", (s * 0.27, -0.34, 0.085), (0.15, 0.22, 0.09), "haut", CREME * 0.85)
    flausch(fig, f, 4000, lambda R: 0.03 * smooth(0, 0.05, R[:, 2]), CREME, nclump=300)
def ap(P, tl, C, t):          # Apfel rollt nicht mit, sondern fliegt senkrecht
    return P + np.stack([C("dx", tl) * 0.3, 0 * tl, C("apfel", tl) * 0.95], 1)
def frei(P, tl, C, t):
    sq = float(C("squash", t))
    P = turn(P, np.array([0, 0, 1.5]), "y", C("lean", tl) + 6.283 * 0)
    P = P + [0.0, 0, 0.0]
    P[:, 2] += (1.34) * sq * 0.9 + C("apfel", tl) * 1.0
    P[:, 0] += 1.1 * C("lean", tl) + 0.4 * C("dx", tl)
    return P
def frei_part(*a, **k):
    p = ell(*a, **k); p.free = True; return p
U, F = sphere(60, 44)
r = 1 - 0.18 * np.exp(-((1 - np.abs(U[:, 2])) / 0.09)) - 0.06 * np.clip(-U[:, 2], 0, 1)
V = U * 0.17 * r[:, None] + [0, -0.02, 1.55]
k = smooth(0.3, 0.9, np.sin(U[:, 0] * 3 + 1) * U[:, 2])[:, None]
Part(fig, "apfel", V, F, M["lack"], srgb(0xe2202e) * (1 - k * 0.6) + srgb(0xffb52e) * 0.6 * k, anim=frei, free=True)
q = np.linspace(0, 1, 16)
p = pipe(fig, "stiel", np.stack([0.04 * q ** 2, -0.02 + 0 * q, 1.67 + 0.12 * q], 1), 0.012, "holz", srgb(0x6b4a2f), frei, 8); p.free = True
p = ell(fig, "blatt", (0.10, -0.03, 1.76), (0.085, 0.014, 0.038), "vinyl", srgb(0x5fb534), frei, R=rot("y", -0.4)); p.free = True
if __name__ == "__main__":
    los(fig, C, "igel", 2.85, 1.2)
