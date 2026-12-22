"""Gespensti: schwebt. Tippen: duckt sich, wächst mit „BUH!“ in die Höhe, dreht sich verschämt und kichert."""
from kit import *
tap = {**FACE(c=0.30, l=0.98, a=1.62, b=2.45), **ARMS(1.5, c=0.30, l=0.98, a=1.62, n=4, st=0.2, low=0.7),
       "squash": [(0, 0), (0.30, -0.34), (0.44, 0.30), (0.62, 0.20), (0.85, 0.22), (1.05, -0.12), (1.25, 0.05), (1.45, 0), (2.8, 0)],
       "jump": [(0, 0), (0.30, -0.08), (0.46, 0.16), (0.9, 0.14), (1.1, -0.02), (1.35, 0.08), (1.7, 0.02), (2.8, 0)],
       "yaw": [(0, 0), (0.30, 0), (0.95, 0), (1.08, -0.3), (1.55, 6.5), (1.7, 6.283), (2.8, 6.283)],
       "lean": SWAY(1.65, 4, 0.2, 0.10), "nod": [(0, 0), (0.3, 0.2), (0.46, -0.25), (0.9, -0.2), (1.1, 0.1), (1.4, 0), (2.8, 0)]}
tap["grin"] = [(0, 0), (0.44, -0.75), (0.92, -0.65), (1.2, 0), (1.65, 0.5), (2.4, 0.4), (2.8, 0)]
tap["open"] = [(0, 0), (0.28, 0.05), (0.42, 1.35), (0.9, 1.2), (1.05, 0.1), (1.5, 0.1), (1.62, 1.0), (1.74, .6), (1.83, 1), (1.95, .6), (2.04, 1), (2.16, .6), (2.25, 1), (2.37, .6), (2.6, 0), (2.8, 0)]
C, fig = start(tap, {"jump": [(0.05, 2, 0.2)], "squash": [(0.015, 2, 0.4)]})
nu, nv = 140, 90
a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
v = np.linspace(0, 1, nv)
r = PchipInterpolator([0, .06, .15, .30, .45, .70, .86, .88, 1], [0.004, .26, .44, .59, .63, .70, .78, .72, .45])(v)
z = PchipInterpolator([0, .06, .15, .30, .45, .70, .86, .88, 1], [2.0, 1.96, 1.83, 1.53, 1.20, .70, .24, .25, .75])(v)
A, R_ = np.meshgrid(a, r)
Z = np.broadcast_to(z[:, None], A.shape)
V = np.stack([np.cos(A) * R_, np.sin(A) * R_ * 0.88, Z], -1).reshape(-1, 3)
F = [f[::-1] for f in grid_faces(nu, nv, True)]
def saum(P, tl, C, t):
    w = smooth(1.05, 0.2, P[:, 2]) ** 1.5
    an = np.arctan2(P[:, 1], P[:, 0])
    k = np.cos(6 * an + phase(C, t, 1)) + 0.4 * np.sin(4 * an - phase(C, t, 2))
    f = 1 + 0.085 * w * k
    return np.stack([P[:, 0] * f, P[:, 1] * f, P[:, 2] + 0.05 * w * np.sin(6 * an + phase(C, t, 1) + 1)], 1)
k = smooth(1.3, 0.2, V[:, 2])[:, None]
col = srgb(0xfbfaff) * (1 - 0.6 * k) + srgb(0xa9b2ff) * 0.6 * k
innen = np.repeat(v > 0.87, nu)[:, None]
col = np.where(innen, srgb(0x6a6fc0), col)
b = Part(fig, "tuch", V, F, M["weich"], blush(V, col, [(-.36, 1.16), (.36, 1.16)], 0.15), anim=saum)
Gesicht(fig, b, 0.20, 1.40, 0.165, 0x6a4fd0, 0xeeeeff, mz=1.08, mw=0.17, mh=0.20, lidmat="weich", brow=0x8f93c8)
for s, n in ((-1, "armL"), (1, "armR")):
    p0 = np.array([s * 0.56, -0.08, 1.08])
    pill(fig, "arm", p0, p0 + [s * 0.30, -0.10, -0.10], 0.13, 0.12, "weich", srgb(0xf4f4ff), arm_anim(n, p0, s))
if __name__ == "__main__":
    los(fig, C, "gespenst", 3.05, 1.27)
