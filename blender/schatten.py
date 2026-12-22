"""Blendet den Bodenschatten zum Bildrand hin aus (sonst sieht man in der App einen Kasten). python schatten.py quelle ziel"""
import glob, os, sys
import cv2
import numpy as np
src, dst = sys.argv[1:]
os.makedirs(dst, exist_ok=True)
mask = None
for f in sorted(glob.glob(f"{src}/idle_*.png") + glob.glob(f"{src}/tap_*.png")):
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if mask is None:
        h, w = im.shape[:2]
        s = lambda d, n: (lambda t: t * t * (3 - 2 * t))(np.clip(d / n, 0, 1))
        x, y = np.arange(w), np.arange(h)[:, None]
        mask = (s(np.minimum(x, w - 1 - x) - 4.0, w * 0.22) * s(h - 1 - y - 2.0, h * 0.07)).astype(np.float32)
    dark = im[..., :3].max(2) < 14                      # Schatten ist reines Schwarz mit wenig Deckkraft
    a = im[..., 3]
    im[..., 3] = np.where(dark & (a < 200), a * mask, a).astype(np.uint8)
    cv2.imwrite(f"{dst}/{os.path.basename(f)}", im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
