#!/usr/bin/python3
"""AnodizedOS wallpapers (own work, CC0): the perforated aluminium of the Power Mac G5 case, bare by day and anodised dark by night. achtergrond.py OUTDIR [rand]
Pattern measured on a photo of a real case: rows along the case with holes A apart, the next row A/2 lower and shifted A/2 (a square grid turned 45 degrees), hole about half of A.
The metal is matt, as on the case. The holes fill the whole picture (his wish). With `rand` you look at the upper right corner of the case, with a smooth edge at the top and the right."""
import sys, numpy as np
from PIL import Image
W, H = 2560, 1600; A = 60; R = .255 * A
y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x / W, y / H; rng = np.random.default_rng(11)
FULL = sys.argv[2:] != ["rand"]
SIDE, TOP = (-2 * A + 10, -2 * A + 10) if FULL else (300, 92); x0 = W - SIDE; y0 = TOP + R; K = 5.5 * A   # x0, y0: the outermost hole at the upper right; K: radius of the corner of the field
def grid(o):
    i, j = np.round((x0 - o - x) / A), np.round((y - y0 - o) / A); qx, qy = i * A + o, j * A + o; dx, dy = x - (x0 - qx), y - (y0 + qy)
    ok = (i >= 0) & (j >= 0) & (FULL | ~((qx < K) & (qy < K) & (np.hypot(K - qx, K - qy) > K + 4))); return np.where(ok, np.hypot(dx, dy), 1e3), dx, dy
a, b = grid(0), grid(A / 2); k = a[0] < b[0]; r, dy = np.where(k, a[0], b[0]), np.where(k, a[2], b[2])
def step(e, w): t = np.clip((r - e + w) / (2 * w), 0, 1); return 1 - t * t * (3 - 2 * t)
hole = step(R, .8); dx = np.where(k, a[1], b[1])
# inside a hole: shadow of the upper edge, and at the bottom the lit wall of the plate, about a sixth of the hole high
wall_ = np.clip((np.hypot(dx, dy + 5.0) - R + .8) / 1.6, 0, 1); fall = np.clip(dy / R * .5 + .5, 0, 1)
rim = np.exp(-((r - R - 1.1) / 1.0) ** 2) * np.clip(dy / R, -1, 1)
grain = rng.normal(0, 1, (H, W)).astype(np.float32); s = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); grain = grain * .7 + np.repeat(np.repeat(s, 2, 0), 2, 1) * .5
light = np.exp(-(((u - .34 - .20 * (.5 - v)) / .34) ** 2)) * (1 - .35 * v) + .35 * np.exp(-(((u - .97) / .16) ** 2))
def make(name, top, bottom, bright, inside, wall, edge, noise):
    m = np.array(top, np.float32) * (1 - v[..., None]) + np.array(bottom, np.float32) * v[..., None] + (light * bright + grain * noise + rim * edge)[..., None]
    lo = np.array(inside, np.float32) * (.72 + .28 * fall[..., None]); h = lo + (np.array(wall, np.float32) - lo) * wall_[..., None] * (.8 + .2 * light[..., None])
    Image.fromarray(np.clip(m * (1 - hole[..., None]) + h * hole[..., None], 0, 255).astype(np.uint8)).save(f"{sys.argv[1]}/{name}.jpg", quality=93, subsampling=0)
make("Perforated-Light", (205, 208, 213), (176, 180, 187), 30, (112, 117, 125), (164, 168, 175), 14, 1.3)
make("Perforated-Dark", (47, 50, 56), (29, 31, 36), 17, (13, 14, 17), (36, 39, 45), 8, .9)
