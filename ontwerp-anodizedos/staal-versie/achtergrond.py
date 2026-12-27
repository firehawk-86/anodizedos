#!/usr/bin/python3
"""AnodizedOS wallpapers (CC0, mock-up): one sheet of brushed metal with two bands of light: bare aluminium by day, dark steel by night. achtergrond.py OUTDIR"""
import sys, numpy as np
from PIL import Image
W, H = 2560, 1600; y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x / W, y / H; rng = np.random.default_rng(7)
# brushing: long thin scratches along the sheet
n = rng.normal(0, 1, (H, W + 1200)).astype(np.float32); c = np.cumsum(n, 1); n = (c[:, 1200:] - c[:, :-1200]) / 1200 ** .5; n2 = rng.normal(0, 1, (H, W + 90)).astype(np.float32); c = np.cumsum(n2, 1); n2 = (c[:, 90:] - c[:, :-90]) / 90 ** .5
fine = rng.normal(0, .8, (H, W)).astype(np.float32)
t = np.clip(u * .86 + (1 - v) * .30 - .10 + .045 * np.sin(v * 3.1 + u * 2.2), 0, 1)
sheen = np.exp(-(((u - .30 - .22 * (1 - v)) / .16) ** 2)) + .7 * np.exp(-(((u - .86 - .12 * (1 - v)) / .11) ** 2))
def make(name, cols, bright, brush, shade):
    col = np.stack([np.interp(t, [0, .5, 1], [c[k] for c in cols]) for k in range(3)], -1).astype(np.float32)
    img = col + (sheen * bright)[..., None] + ((n * .75 + n2 * .45) * brush + fine)[..., None] - (shade * v ** 1.6)[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f"{sys.argv[1]}/{name}.jpg", quality=93, subsampling=0)
make("AnodizedOS-Light", [(206, 210, 215), (190, 196, 203), (199, 205, 212)], 34, 2.6, 22)
make("AnodizedOS-Dark", [(38, 42, 47), (30, 34, 40), (36, 42, 50)], 26, 2.1, 16)
