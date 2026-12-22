"""Blubbi: Tippen: zieht die Arme ein, schießt hoch, wirbelt mit fliegenden Tentakeln, macht Blasen und winkt mit allen Armen."""
from kit import *
tap = {**FACE(c=0.26, l=1.15, a=1.45, b=2.5, T=3.0), **HOP(0.34, c=0.26, l=1.15, T=3.0),
       "heb": [(0, 0), (0.24, -0.25), (0.46, 0.35), (0.75, 1.0), (1.0, 0.75), (1.18, 0.0), (1.4, 0.3), (2.5, 0.3), (3.0, 0)],
       "winken": [(0, 0), (1.3, 0), (1.55, 1), (2.45, 1), (2.8, 0), (3.0, 0)], "lean": SWAY(1.45, 4, 0.25, 0.10, 3.0)}
C, fig = start(tap, {"jump": [(0.03, 2, 0.2)]}, T=3.0)
LI, DU, HE = srgb(0xa06ff0), srgb(0x6f42cf), srgb(0xffb6d9)
V, F = lathe([0.42, 0.46, 0.62, 0.90, 1.25, 1.62, 1.86, 1.94], [0.004, 0.30, 0.42, 0.48, 0.60, 0.55, 0.30, 0.004], 130, 110, 0.90)
def farbe(V):
    k = smooth(1.5, 0.5, V[:, 2])[:, None]
    c = LI * (1 - 0.35 * k) + DU * 0.35 * k
    for x, y, z, r in ((-0.30, -0.3, 1.70, .085), (-0.14, -0.3, 1.80, .055), (0.36, -0.2, 1.66, .07), (0.2, 0.4, 1.5, .12), (-0.3, 0.4, 1.3, .1), (0.0, 0.5, 1.7, .08), (0.45, 0.2, 1.2, .08)):
        d = np.linalg.norm((V - [x, y, z]) * [1, 0.45, 1], axis=1)
        q = (smooth(r * 1.1, r * 0.9, d) * 0.75)[:, None]
        c = c * (1 - q) + srgb(0xd6b4ff) * q
    return blush(V, c, [(-.39, 1.07), (.39, 1.07)], 0.115, 0xff6fa0)
b = Part(fig, "kopf", V, F, M["lack"], farbe(V))
G = Gesicht(fig, b, 0.205, 1.27, 0.168, 0x1f9fb0, 0xb48af5, mz=1.0, mw=0.16, mh=0.16, lidmat="lack", brow=0x4f2aa0, off=0.012)
n, nr = 46, 20
q = np.linspace(0, 1, n)
for i in range(8):
    fi = 2 * math.pi * (i + 0.5) / 8 - math.pi / 2
    vorn = max(0.0, -math.sin(fi))
    def pfad(C, t, i=i, fi=fi, vorn=vorn):
        ph = phase(C, t, 2)
        heb, wi = float(C("heb", t - 0.04)), float(C("winken", t))
        w = 0.10 * np.sin(ph + i * 1.7 - 3.5 * q) * q ** 1.2
        r = 0.27 + 0.58 * q * (1 - 0.18 * vorn) - 0.10 * q ** 4 + 0.10 * heb * q
        z = 0.52 - 0.45 * np.sin(np.clip(q * 1.25, 0, 1) * math.pi / 2) + 0.24 * q ** 5 + 0.05
        z = z + heb * (0.50 * q ** 1.3) * (1 - 0.35 * vorn)
        z = z + wi * (1 - 0.8 * vorn) * (0.34 + 0.20 * math.sin(phase(C, t, 11) + i * 2.1)) * q ** 1.6
        z = np.maximum(z + 0.6 * np.abs(w) * (0.4 + heb), 0.07 * (1 - 0.6 * q))
        a = fi + w * 1.6
        return np.stack([np.cos(a) * r, np.sin(a) * r * 0.86, z], 1)
    rad = 0.135 * (1 - q) ** 0.75 + 0.032
    def tent(P, tl, C, t, pfad=pfad, rad=rad):
        p = pfad(C, t)
        T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        S_ = np.cross(T, [0, 0, 1.0]); S_ /= np.linalg.norm(S_, axis=1)[:, None]
        O = np.cross(S_, T)
        a = np.linspace(0, 2 * math.pi, nr, endpoint=False)
        return (p[:, None] + rad[:, None, None] * (np.cos(a)[None, :, None] * S_[:, None] + np.sin(a)[None, :, None] * O[:, None])).reshape(-1, 3)
    a = np.linspace(0, 2 * math.pi, nr, endpoint=False)
    unten = np.tile(smooth(-0.35, -0.75, np.sin(a)), n)[:, None]
    spitze = np.repeat(q, nr)[:, None] ** 2
    col = (LI * (1 - 0.5 * spitze) + srgb(0xc79bff) * 0.5 * spitze) * (1 - unten) + HE * unten
    Part(fig, "arm", np.zeros((n * nr, 3)), grid_faces(nr, n, True) + [tuple(range((n - 1) * nr, n * nr))], M["lack"], col, anim=tent)
# Blasen
def bl(nt):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*srgb(0xbfeaff), 1); p.inputs["Roughness"].default_value = 0.05
    p.inputs["Emission Color"].default_value = (*srgb(0x9fdcff), 1); p.inputs["Emission Strength"].default_value = 0.35
    return p.outputs[0]
U, F = sphere(26, 18)
N = 18
bits = Bits(fig, U, F, N, material("blase", bl), [srgb(0xffffff)])
g = np.random.default_rng(8)
bx, gr = g.uniform(-1.0, 1.0, N), g.uniform(0.045, 0.10, N)
by = np.where(np.arange(N) % 3 == 0, -0.75, 0.5)
st = np.linspace(0.35, 1.9, N)
def fx(t, C):
    if C.mode == "idle":
        k = (t / T_I + np.arange(N) / 4) % 1
        an = np.arange(N) < 4
    else:
        k = np.clip((t - st) / 1.05, 0, 1); an = np.ones(N, bool)
    P = np.stack([bx + 0.07 * np.sin(k * 11 + bx * 9), by, 0.5 + 2.0 * k], 1)
    bits.set(P, gr * smooth(0, 0.12, k) * smooth(1.0, 0.93, k) * an, 0 * k)
fig.fx = fx
if __name__ == "__main__":
    los(fig, C, "krake", 2.95, 1.2)
