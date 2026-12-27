#!/usr/bin/python3
"""ElstarOS wallpapers (CC0): the drilled aluminium of the Power Mac G5 with warm light behind it, light and dark. achtergrond.py OUTDIR [SCALE, 2 = final quality]"""
import sys, numpy as np
from PIL import Image
S = int(sys.argv[2]) if len(sys.argv) > 2 else 2; W, H = 2560, 1600
w, h = W * S, H * S; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h; rng = np.random.default_rng(5)
brush = np.cumsum(rng.normal(0, 1, (h, 1)), 0); brush = rng.normal(0, 1, (h, 1)).astype(np.float32)
def smooth(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# the top 60 lines are solid metal: the menu bar (26 px, up to 54 lines of this picture) lies there, and holes behind its text read badly
p = 44 * S; yy = y - 60 * S; cx, cy = (x % p) - p / 2, (yy % p) - p / 2; r = np.hypot(cx, cy); R = 13.5 * S
hole = (1 - smooth(R - 1.5, R + 1.5, r)) * (yy >= 0); rim = (yy >= 0) * (1 - smooth(1.5 * S, 4 * S, np.abs(r - R - 1.2 * S))) * np.clip(cy / R, -1, 1)
lamp = np.exp(-(((u - .72) / .42) ** 2 + ((v - .30) / .55) ** 2)); lamp2 = np.exp(-(((u - .15) / .35) ** 2 + ((v - .95) / .40) ** 2))
def make(name, top, bottom, inside, glow, bright):
    base = np.array(top)[None, None] * (1 - v[..., None]) + np.array(bottom)[None, None] * v[..., None]
    img = base + brush[..., None] * .35 + (rim * (7 if bright else 5))[..., None] + ((lamp * (10 if bright else 14))[..., None])
    g = np.array(glow[0])[None, None] * lamp[..., None] + np.array(glow[1])[None, None] * lamp2[..., None]
    deep = np.array(inside)[None, None] + g * (1 - .25 * np.clip(-cy / R, 0, 1))[..., None]; deep = np.clip(deep, 0, 255)
    img = img * (1 - hole[..., None]) + deep * hole[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(f"{sys.argv[1]}/{name}.jpg", quality=92)
make("ElstarOS-Light", (238, 238, 240), (199, 200, 207), (152, 154, 163), ((103, 8, -112), (76, -92, -84)), True)
make("ElstarOS-Dark", (46, 47, 52), (24, 24, 28), (11, 10, 12), ((244, 128, 28), (205, 26, 48)), False)
