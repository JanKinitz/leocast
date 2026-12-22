"""Funkelstern: flauschiger Plüschstern mit Zipfelmütze und Stiefelchen.
Tippen: duckt sich, Hampelmann-Sprung mit Drehung, Sternchen fliegen, danach Tänzchen mit Lachen."""
from figlib import *

bpy.ops.wm.read_factory_settings(use_empty=True)
T_I, T_T = 3.5, 2.75
beat = [1.2 + 0.23 * i for i in range(6)]
C = Curves(
    idle={
        "squash": [(0.02, 2, 0)], "lean": [(0.075, 1, 0)], "yaw": [(0.20, 1, 0)], "nod": [(0.02, 2, 0.1)],
        "armL": [(0.13, 2, 0)], "armR": [(0.13, 2, 0.5)], "lid": [blink_at(0.7, 2.6, 2.84)],
        "lookx": [lambda t: 0.26 * (smooth(0.6, 0.8, t) - smooth(1.5, 1.7, t)) - 0.26 * (smooth(1.9, 2.1, t) - smooth(2.6, 2.8, t))],
        "glow": [(0.25, 2, 0)],
    },
    tap={
        "squash": [(0, 0), (0.22, -0.26), (0.34, 0.12), (0.55, 0.02), (0.8, 0.0), (0.9, -0.26), (1.05, 0.10)] + [(b + 0.115 * j, (-0.07, 0.05)[j]) for b in beat for j in (0, 1)][1:] + [(2.6, 0), (2.75, 0)],
        "jump": [(0, 0), (0.24, 0), (0.41, 0.24), (0.57, 0.31), (0.73, 0.18), (0.87, 0)] + [(b + 0.115 * j, (0, 0.07)[j]) for b in beat for j in (0, 1)] + [(2.6, 0), (2.75, 0)],
        "yaw": [(0, 0), (0.22, -0.35), (0.87, 6.5), (1.03, 6.2), (1.18, 6.283), (2.75, 6.283)],
        "lean": [(0, 0), (0.95, 0)] + [(b + 0.115, 0.17 * (-1) ** i) for i, b in enumerate(beat)] + [(2.6, 0), (2.75, 0)],
        "nod": [(0, 0), (0.2, 0.15), (0.42, -0.1), (0.92, 0.12), (1.2, -0.05), (2.3, -0.05), (2.75, 0)],
        "armL": [(0, 0), (0.2, -0.55), (0.42, 0.75), (0.7, 0.6), (0.9, -0.3)] + [(b + 0.115, (0.75, -0.15)[i % 2]) for i, b in enumerate(beat)] + [(2.62, 0), (2.75, 0)],
        "armR": [(0, 0), (0.2, -0.55), (0.42, 0.75), (0.7, 0.6), (0.9, -0.3)] + [(b + 0.115, (-0.15, 0.75)[i % 2]) for i, b in enumerate(beat)] + [(2.62, 0), (2.75, 0)],
        "legs": [(0, 0), (0.24, 0), (0.45, 0.45), (0.66, 0.4), (0.86, 0), (2.75, 0)],
        "open": [(0, 0), (0.2, 0.1), (0.38, 1.0), (0.8, 0.85), (0.92, 0.3), (1.15, 0.9)] + [(b + 0.115 * j, (0.6, 0.95)[j]) for b in beat for j in (0, 1)][1:] + [(2.6, 0.05), (2.75, 0)],
        "grin": [(0, 0), (0.4, 0.2), (1.2, 0.5), (2.3, 0.4), (2.75, 0)],
        "joy": [(0, 0), (1.02, 0), (1.2, 1), (2.35, 1), (2.52, 0), (2.75, 0)],
        "lid": [(0, 0), (0.12, 0.5), (0.24, 0.45), (0.32, 0), (0.86, 0), (0.92, 0.7), (1.03, 0), (2.75, 0)],
        "wide": [(0, 0), (0.24, 0), (0.42, 1), (0.8, 0.7), (1.0, 0), (2.75, 0)],
        "lookz": [(0, 0), (0.2, 0.25), (0.5, 0.1), (1, 0), (2.75, 0)],
    },
    T_idle=T_I, T_tap=T_T)
fig = Figure(C)
GOLD, LIGHT, ORANGE, PINK, RED = srgb(0xffd21f), srgb(0xfff08a), srgb(0xffab2e), srgb(0xff7f8f), srgb(0xe02433)
skin = mat_basic("haut", rough=0.6, sss=0.2, sheen=0.4)
glatt = mat_basic("glatt", rough=0.3, coat=0.6)
filz = mat_basic("filz", rough=0.85, sheen=0.8, bump=(28, 0.25, 0.02))
eyem = mat_basic("auge", rough=0.08, coat=1.0, spec=0.6)
mouthm = mat_basic("mund", rough=0.35, coat=0.4)
fell = mat_hair(tip=1.6, root=0.95)

ZC = 1.02
def radius(a):
    """Umriss: fünf weiche, runde Zacken"""
    k = (1 + np.cos(5 * (a - math.pi / 2))) / 2
    return 0.56 + 0.40 * k ** 1.35
nu, nr = 160, 26
a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
rows = []
for q in np.linspace(-1, 1, 2 * nr + 1):      # hinten Mitte → Rand → vorn Mitte
    rho = math.cos(q * math.pi / 2) if abs(q) < 1 else 0.004
    rr = radius(a) * rho
    # dicke Mitte, Zacken schlanker, aber überall rund
    thick = 0.36 * np.sin(np.abs(q) * math.pi / 2) ** 0.8 * (0.60 + 0.40 * np.exp(-(rr / 0.55) ** 2)) * (0.8 + 0.2 * 0.56 / radius(a))
    rows.append(np.stack([np.cos(a) * rr, -np.sign(q) * thick, ZC + np.sin(a) * rr], 1))
V = np.concatenate(rows)
F = grid_faces(nu, 2 * nr + 1, True)

def limbs(P, tl, C, t):
    P = P.copy()
    for s, n in ((-1, "armL"), (1, "armR")):
        w = smooth(0.34, 0.85, s * P[:, 0]) * smooth(0.70, 0.95, P[:, 2])
        P = turn(P, np.array([s * 0.40, 0, 1.15]), "y", -s * C(n, tl - 0.07 * w), w)
        w = smooth(0.95, 0.40, P[:, 2]) * smooth(0.02, 0.2, s * P[:, 0])
        P = turn(P, np.array([s * 0.22, 0, 0.75]), "y", -s * C("legs", tl), w)
    return P

body = Part(fig, "stern", V, F, skin, GOLD * 0.8, anim=limbs)
bvh = fig.bvh(body)
def front(x, z, off=0.0):
    h = bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    return np.array([x, h[0].y - off, z])

EX, EZ, ER = 0.175, 1.13, 0.142
mouth = Mouth(fig, bvh, 0, 0.90, 0.15, 0.17, mouthm, off=0.05, curve=0.42)
for s in (-1, 1):
    Eye(fig, front(s * EX, EZ) + np.array([0, 0.045, 0]), ER, 0x7a3d10, 0xffc62a, s, skin, eyem, yaw=0.10)
    c = front(s * 0.185, 1.335, 0.05)
    q = np.linspace(-1, 1, 24)
    VV, FF = tube(np.stack([c[0] + q * 0.06, c[1] + 0.02 * q ** 2, c[2] - 0.025 * q ** 2 - s * q * 0.012], 1), 0.018 * np.sqrt(1.02 - q ** 2) + 0.003, 12)
    Part(fig, "braue", VV, FF, skin, srgb(0xb86a10), anim=lambda P, tl, C, t: P + np.array([0, 0, 0.05]) * (C("wide", tl) + 0.5 * C("joy", tl))[:, None])

def blen(R):
    L = np.full(len(R), 0.062)
    f = R[:, 1] < 0
    for s in (-1, 1):
        d = np.hypot(R[:, 0] - s * EX, (R[:, 2] - EZ) / 1.12)
        L = np.where(f, L * (0.1 + 0.9 * smooth(ER * 0.9, ER * 1.5, d)), L)
        L = np.where((R[:, 2] < 0.36) & (s * R[:, 0] > 0), 0, L)       # im Stiefel
    return np.where(R[:, 2] > 1.72, 0, L)                               # unter der Mütze

def bcol(R):
    d = np.hypot(R[:, 0], R[:, 2] - ZC)
    k = smooth(0.15, 0.95, d)[:, None]
    c = (LIGHT * 0.55 + GOLD * 0.45) * (1 - k) + (GOLD * 0.45 + ORANGE * 0.55) * k
    for s in (-1, 1):
        q = np.hypot(R[:, 0] - s * 0.335, (R[:, 2] - 0.975) * 1.25)
        k = (smooth(0.11, 0.03, q) * (R[:, 1] < 0) * 0.85)[:, None]
        c = c * (1 - k) + PINK * k
    return c

def comb(R):
    d = np.stack([R[:, 0], 0 * R[:, 0], R[:, 2] - ZC], 1)
    return d * 0.55 + np.array([0, 0, -0.12])

Fur(fig, body, 52000, blen, bcol, fell, comb=comb, clump=0.45, nclump=2600, swing=0.03, npt=5, radius=0.0038,
    mask=lambda R, t, C: 1 - 0.97 * mouth.inside(R[:, 0], R[:, 2], C, t, 0.03) * (R[:, 1] < 0))

# Stiefelchen
for s in (-1, 1):
    c = np.array([s * 0.50, 0, 0.30])
    q = np.linspace(0, 1, 30)
    path = np.stack([c[0] + s * 0.03 * q, -0.0 - 0.02 * q, 0.40 - 0.28 * q], 1)
    VV, FF = tube(path, 0.165 + 0.02 * q, 28)
    Part(fig, "schaft", VV, FF, filz, RED, anim=limbs)
    U, FF = sphere(40, 28)
    VV = U * np.array([0.19, 0.27, 0.15]) + np.array([c[0] + s * 0.03, -0.10, 0.145])
    VV[:, 2] = np.maximum(VV[:, 2], 0.03)
    Part(fig, "schuh", VV, FF, filz, RED, anim=limbs)
    al = np.linspace(0, 2 * math.pi, 41)
    ring = np.stack([c[0] + 0.165 * np.cos(al), 0.165 * np.sin(al), 0.41 + 0 * al], 1)
    VV, FF = tube(ring, 0.055, 14, caps=False)
    rp = Part(fig, "rand", VV, FF, filz, srgb(0xf4f1ea), anim=limbs)
    Fur(fig, rp, 5000, lambda R: 0.055 + 0 * R[:, 0], lambda R: srgb(0xfffaf0) + 0 * R, fell, comb=(0, 0, -0.1), clump=0.3, nclump=400, swing=0.03, npt=4)

# Zipfelmütze: wippt mit Verzögerung nach
q = np.linspace(0, 1, 70)
hx = 0.02 + 0.46 * smooth(0.25, 1.0, q) ** 1.1
hz = 1.66 + 0.62 * np.sin(np.clip(q * 1.25, 0, 1.25) * math.pi / 2) - 0.30 * smooth(0.65, 1.0, q)
path = np.stack([hx, 0 * q, hz], 1)
def hat(P, tl, C, t):
    w = np.clip((P[:, 2] - 1.70) / 0.5 + np.clip(P[:, 0] - 0.05, 0, 1) * 1.6, 0, 1.3)
    ang = 3.0 * (C("lean", tl) - C("lean", tl - 0.16)) + 0.35 * (C("squash", tl - 0.05) - C("squash", tl - 0.20)) + 0.05 * np.sin(2 * np.pi * 2 * t / T_I) * (C.mode == "idle")
    lift = 0.9 * (C("jump", tl - 0.10) - C("jump", tl))
    P = turn(P, np.array([0.05, 0, 1.72]), "y", -np.clip(ang, -0.55, 0.55), np.minimum(w, 1))
    P = P + np.stack([0 * w, 0 * w, np.clip(lift, -0.07, 0.10) * w], 1)
    tl -= 0.02 * w
    return P
r = 0.265 * (1 - q) ** 0.72 + 0.035
r = r * (1 + 0.035 * np.sin(q * 30) * smooth(0.2, 0.5, q))
VV, FF = tube(path, r, 40)
VV[:, 1] *= 0.92
Part(fig, "muetze", VV, FF, filz, RED, anim=hat)
al = np.linspace(0, 2 * math.pi, 61)
VV, FF = tube(np.stack([0.02 + 0.265 * np.cos(al), 0.25 * np.sin(al), 1.665 + 0.0 * al], 1), 0.062, 16, caps=False)
rp = Part(fig, "muetzenrand", VV, FF, filz, srgb(0xf4f1ea), anim=hat)
WHITE = lambda R: srgb(0xfffaf0) + 0 * R
Fur(fig, rp, 9000, lambda R: 0.07 + 0 * R[:, 0], WHITE, fell, comb=(0, 0, -0.1), clump=0.3, nclump=700, swing=0.03, npt=4)
U, FF = sphere(36, 24)
bp = Part(fig, "bommel", U * 0.075 + path[-1] + np.array([0.02, 0, -0.03]), FF, filz, srgb(0xf4f1ea), anim=hat)
Fur(fig, bp, 6000, lambda R: 0.07 + 0 * R[:, 0], WHITE, fell, comb=(0, 0, -0.1), clump=0.3, nclump=350, swing=0.03, npt=4)

# Fliegende Sternchen
SV, SF = star_shape(5, 0.5, 0.35)
leucht = mat_basic("leucht", rough=0.3, emit=1.1)
NB = 16
bits = Bits(fig, SV, SF, NB, leucht, [srgb(0xffe066), srgb(0xfff3b0), srgb(0xffb52e), srgb(0xff9ab0)])
g = np.random.default_rng(3)
ang = np.linspace(0.0, math.pi, NB) + g.normal(0, 0.10, NB)
spd = 0.95 + 0.35 * g.random(NB)
def fx(t, C):
    if C.mode == "idle":     # zwei, drei Sternchen funkeln ringsum
        ph = (t / T_I * 2 + np.arange(NB) / 4) % 1
        P = np.stack([np.cos(np.arange(NB) * 2.4) * 1.12, 0.15 + 0 * ang, 1.25 + 0.75 * np.sin(np.arange(NB) * 2.4)], 1)
        size = np.where(np.arange(NB) < 4, 0.075 * np.clip(np.sin(ph * math.pi * 2), 0, 1) ** 2, 0)
        bits.set(P, size, ph * 1.5)
        return
    k = np.clip((t - 0.36) / 1.25, 0, 1)
    d = 1 - (1 - k) ** 2.6
    P = np.stack([np.cos(ang) * (0.45 + spd * d * 0.72), np.where(np.arange(NB) % 2, -0.55, 0.35), 1.45 + np.sin(ang) * (0.25 + spd * d * 0.62) - 0.75 * k ** 2], 1)
    size = (0.075 + 0.05 * (np.arange(NB) % 3 == 0)) * min(1, k * 8) * (1 - smooth(0.6, 1.0, k))
    if t < 0.36:
        size = size * 0
    bits.set(P, size, k * 5 + np.arange(NB), k * 6 + np.arange(NB))
fig.fx = fx

if __name__ == "__main__":
    stage(samples=int(os.environ.get("SPP", 12)), height=3.15, cam_z=1.33)
    main(fig, C, os.environ.get("OUT", "/home/claude/out/stern"))
