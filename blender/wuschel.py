"""Wuschel: türkises Zottelmonster mit Hörnchen. Tippen: duckt sich, springt mit Drehung, landet, kichert und winkt."""
from figlib import *

bpy.ops.wm.read_factory_settings(use_empty=True)
T_I, T_T = 3.5, 2.8
C = Curves(
    idle={
        "squash": [(0.022, 2, 0)], "lean": [(0.055, 1, 0)], "yaw": [(0.16, 1, 0)], "nod": [(0.02, 2, 0.1)],
        "armL": [(0.10, 2, 0.15)], "armR": [(0.10, 2, 0.4)], "lid": [blink_at(0.95, 2.75, 3.0)],
        "lookx": [lambda t: 0.28 * (smooth(0.8, 1.0, t) - smooth(1.6, 1.8, t)) - 0.28 * (smooth(1.9, 2.1, t) - smooth(2.8, 3.0, t))],
        "lookz": [lambda t: 0.10 * (smooth(0.8, 1.0, t) - smooth(1.6, 1.8, t))],
        "brow": [(0.12, 2, 0.2)], "tail": [(0.3, 2, 0)],
    },
    tap={
        "squash": [(0, 0), (0.22, -0.30), (0.34, 0.15), (0.55, 0.05), (0.78, 0.14), (0.88, -0.30), (1.04, 0.13), (1.2, -0.07), (1.36, 0.03)]
        + [(1.36 + 0.11 * i, 0.045 * (-1) ** i * (1 - i / 10)) for i in range(1, 10)] + [(2.5, 0), (2.8, 0)],
        "jump": [(0, 0), (0.24, 0), (0.40, 0.31), (0.56, 0.44), (0.70, 0.31), (0.84, 0), (2.8, 0)],
        "yaw": [(0, 0), (0.22, -0.35), (0.84, 6.55), (1.0, 6.2), (1.15, 6.283), (2.8, 6.283)],
        "lean": [(0, 0), (0.9, 0), (1.35, 0.10), (1.6, -0.08), (1.85, 0.08), (2.1, -0.05), (2.45, 0), (2.8, 0)],
        "nod": [(0, 0), (0.2, 0.18), (0.4, -0.12), (0.9, 0.15), (1.2, -0.1), (2.2, -0.08), (2.8, 0)],
        "armL": [(0, 0), (0.2, -0.45), (0.42, 1.9), (0.7, 1.7), (0.9, 0.1), (1.2, 0.5), (2.2, 0.4), (2.8, 0)],
        "armR": [(0, 0), (0.2, -0.45), (0.42, 1.9), (0.7, 1.7), (0.9, 0.2), (1.25, 2.0), (1.42, 1.45), (1.59, 2.05), (1.76, 1.45), (1.93, 2.05), (2.10, 1.5), (2.45, 0.2), (2.8, 0)],
        "open": [(0, 0), (0.2, 0.05), (0.38, 1.0), (0.8, 0.9), (0.9, 0.3), (1.15, 1.0)] + [(1.15 + 0.11 * i, 0.72 if i % 2 else 1.0) for i in range(1, 10)] + [(2.45, 0.1), (2.7, 0), (2.8, 0)],
        "grin": [(0, 0), (0.4, 0.3), (1.2, 0.6), (2.1, 0.5), (2.7, 0), (2.8, 0)],
        "joy": [(0, 0), (1.0, 0), (1.18, 1), (2.15, 1), (2.32, 0), (2.8, 0)],
        "lid": [(0, 0), (0.12, 0.55), (0.24, 0.5), (0.32, 0), (0.84, 0), (0.9, 0.7), (1.02, 0), (2.8, 0)],
        "wide": [(0, 0), (0.24, 0), (0.42, 1), (0.8, 0.8), (1.0, 0), (2.8, 0)],
        "brow": [(0, 0), (0.2, -0.5), (0.42, 1.2), (0.9, 0), (1.2, 0.7), (2.1, 0.6), (2.6, 0), (2.8, 0)],
        "lookz": [(0, 0), (0.2, 0.3), (0.5, 0.15), (1, 0), (2.8, 0)],
        "tail": [(0, 0), (2.8, 0)],
    },
    T_idle=T_I, T_tap=T_T)
fig = Figure(C)

TEAL, DEEP, MINT, PINK = srgb(0x12b5a4), srgb(0x0a7f86), srgb(0x5eead4), srgb(0xff7fa5)
skin = mat_basic("haut", rough=0.6, sss=0.2, sheen=0.4)
smoothm = mat_basic("glatt", rough=0.35, coat=0.3, sss=0.25)
eyem = mat_basic("auge", rough=0.08, coat=1.0, spec=0.6)
mouthm = mat_basic("mund", rough=0.35, coat=0.4)
fell = mat_hair()

# Körper: weiche Birne
U, F = sphere(96, 64)
zc = 0.86
prof = 1 + 0.10 * np.clip(-U[:, 2], -1, 1) - 0.05 * np.clip(U[:, 2], 0, 1) ** 2
B = np.stack([U[:, 0] * 0.70 * prof, U[:, 1] * 0.62 * prof, zc + U[:, 2] * 0.70], 1)
body = Part(fig, "koerper", B, F, skin, DEEP * 0.5)
bvh = fig.bvh(body)

def front(x, z, off=0.0):
    h = bvh.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
    return np.array([x, h[0].y - off, z])

mouth = Mouth(fig, bvh, 0, 0.80, 0.21, 0.24, mouthm, off=0.085, teeth=1, curve=0.38)
eyes = [Eye(fig, front(s * 0.215, 1.12) + np.array([0, 0.05, 0]), 0.185, 0x8a4b14, 0x0d9a90, s, skin, eyem) for s in (-1, 1)]

def blen(R):
    top = smooth(1.2, 1.55, R[:, 2])
    L = 0.17 + 0.13 * top * smooth(0.34, 0.12, np.abs(R[:, 0]))
    f = R[:, 1] < 0
    for s in (-1, 1):
        d = np.hypot((R[:, 0] - s * 0.215), (R[:, 2] - 1.12) / 1.12)
        L = np.where(f, L * (0.12 + 0.88 * smooth(0.15, 0.34, d)), L)
    d = np.hypot(R[:, 0] / 0.42, (R[:, 2] - 0.9) / 0.32)
    return np.where(f, L * (0.5 + 0.5 * smooth(0.6, 1.3, d)), L)

def bcol(R):
    k = smooth(0.3, 1.4, R[:, 2])[:, None]
    c = DEEP * (1 - k) + TEAL * k
    k = smooth(1.35, 1.6, R[:, 2])[:, None]
    c = c * (1 - k) + (TEAL * 0.4 + MINT * 0.6) * k
    belly = smooth(1.1, 0.5, np.hypot(R[:, 0] / 0.40, (R[:, 2] - 0.55) / 0.30))[:, None] * (R[:, 1:2] < 0)
    c = c * (1 - 0.75 * belly) + MINT * 0.75 * belly
    for s in (-1, 1):
        d = np.hypot(R[:, 0] - s * 0.40, (R[:, 2] - 0.90) * 1.2)
        k = (smooth(0.15, 0.05, d) * (R[:, 1] < 0) * 0.85)[:, None]
        c = c * (1 - k) + PINK * k
    spots = np.sin(R[:, 0] * 9 + 1) * np.sin(R[:, 1] * 8 + 2) * np.sin(R[:, 2] * 8)
    k = (smooth(0.35, 0.5, spots) * 0.5 * (R[:, 1] > -0.25))[:, None]
    return c * (1 - k) + DEEP * 0.6 * k

def comb(R):
    x, z = R[:, 0], R[:, 2]
    out = np.stack([np.sign(x) * 0.25 * np.clip(np.abs(x) * 3, 0, 1), 0 * x, -0.75 + 0 * x], 1)
    up = smooth(1.3, 1.52, z)[:, None]
    tuft = np.stack([x * 0.6, -0.15 + 0 * x, 0.35 + 0 * x], 1)
    return out * (1 - up) + tuft * up

def bmask(R, t, C):
    return 1 - 0.97 * mouth.inside(R[:, 0], R[:, 2], C, t, 0.05) * (R[:, 1] < 0)

Fur(fig, body, 46000, blen, bcol, fell, comb=comb, mask=bmask, swing=0.035, nclump=900)

# Arme und Füße
def arm(side):
    p0, p1 = np.array([side * 0.60, -0.10, 0.92]), np.array([side * 0.80, -0.22, 0.55])
    V, F = capsule(p0, p1, 0.115, 0.135)
    name = "armR" if side > 0 else "armL"
    def an(P, tl, C, t):
        w = np.clip(np.linalg.norm(P - p0, axis=1) / 0.4, 0, 1)
        return turn(P, p0, "y", -side * C(name, tl - 0.05 * w), 0.75 + 0.25 * w)
    a = Part(fig, "arm", V, F, skin, DEEP * 0.5, anim=an)
    Fur(fig, a, 7000, lambda R: 0.12 + 0 * R[:, 0], lambda R: DEEP * 0.5 + TEAL * 0.5 + 0 * R, fell, comb=(side * 0.1, 0, -0.6), nclump=160, swing=0.045)
    # Pfotenballen
for s in (-1, 1):
    arm(s)
    U, F = sphere(48, 30)
    V = U * np.array([0.21, 0.30, 0.135]) + np.array([s * 0.32, -0.24, 0.13])
    ft = Part(fig, "fuss", V, F, skin, DEEP * 0.5)
    Fur(fig, ft, 7000, lambda R: 0.075 * smooth(0.0, 0.08, R[:, 2]), lambda R: DEEP * 0.4 + TEAL * 0.6 + 0 * R, fell, comb=(0, -0.5, -0.3), nclump=160, swing=0.03)
    for i in (-1, 0, 1):  # Krallen-Zehen
        U2, F2 = sphere(24, 16)
        Part(fig, "zeh", U2 * np.array([0.045, 0.06, 0.045]) + np.array([s * 0.32 + i * 0.105, -0.55 + 0.03 * abs(i), 0.075]), F2, smoothm, srgb(0xffe9b8))
    # Hörnchen, leicht gebogen mit Rillen
    q = np.linspace(0, 1, 40)
    path = np.stack([s * (0.36 + 0.30 * q - 0.13 * q ** 3), 0 * q - 0.12, 1.36 + 0.60 * q ** 0.9], 1)
    V, F = tube(path, 0.125 * (1 - q) ** 0.7 * (1 + 0.05 * np.sin(q * 34)) + 0.012, 28)
    k = np.repeat(q, 28)[:, None]
    Part(fig, "horn", V, F, smoothm, srgb(0xffd98a) * (1 - k) + srgb(0xff9f5a) * k)
    # Augenbraue
    q = np.linspace(-1, 1, 24)
    c = front(s * 0.225, 1.36, 0.13)
    path = np.stack([c[0] + q * 0.095, c[1] + 0.03 * q ** 2, c[2] - 0.035 * q ** 2 - s * q * 0.02], 1)
    V, F = tube(path, 0.03 * np.sqrt(1.02 - q ** 2) + 0.004, 14)
    Part(fig, "braue", V, F, skin, DEEP * 0.35, anim=lambda P, tl, C, t: P + np.array([0, 0, 0.055]) * C("brow", tl)[:, None])
# Nase
U, F = sphere(40, 28)
Part(fig, "nase", U * np.array([0.075, 0.06, 0.055]) + front(0, 0.945, 0.10), F, smoothm, srgb(0xff8f6b))

if __name__ == "__main__":
    stage(samples=int(os.environ.get("SPP", 12)), height=3.0, cam_z=1.25)
    main(fig, C, os.environ.get("OUT", "/home/claude/out/wuschel"))
