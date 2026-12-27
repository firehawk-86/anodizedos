#!/usr/bin/python3
"""Own wallpapers (CC0): the drilled aluminium of the Power Mac G5, light and dark. achtergrond.py OUTDIR"""
import sys, numpy as np
from PIL import Image
W, H, S = 2560, 1600, 2
w, h = W * S, H * S; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w, y / h; rng = np.random.default_rng(5)
brush = np.cumsum(rng.normal(0, 1, (h, 1)), 0); brush = rng.normal(0, 1, (h, 1)).astype(np.float32)
def smooth(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
p = 44 * S; cx, cy = (x % p) - p / 2, (y % p) - p / 2; r = np.hypot(cx, cy); R = 13.5 * S
hole = 1 - smooth(R - 1.5, R + 1.5, r); rim = (1 - smooth(1.5 * S, 4 * S, np.abs(r - R - 1.2 * S))) * np.clip(cy / R, -1, 1)
lamp = np.exp(-(((u - .72) / .42) ** 2 + ((v - .30) / .55) ** 2)); lamp2 = np.exp(-(((u - .15) / .35) ** 2 + ((v - .95) / .40) ** 2))
def make(name, top, bottom, inside, glow, bright):
    base = np.array(top)[None, None] * (1 - v[..., None]) + np.array(bottom)[None, None] * v[..., None]
    img = base + brush[..., None] * .35 + (rim * (7 if bright else 5))[..., None] + ((lamp * (10 if bright else 14))[..., None])
    g = np.array(glow[0])[None, None] * lamp[..., None] + np.array(glow[1])[None, None] * lamp2[..., None]
    deep = np.array(inside)[None, None] + g * (1 - .25 * np.clip(-cy / R, 0, 1))[..., None]; deep = np.clip(deep, 0, 255)
    img = img * (1 - hole[..., None]) + deep * hole[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(f"{sys.argv[1]}/{name}.jpg", quality=92)
make("AnodizedOS-Light", (236, 237, 240), (196, 198, 206), (150, 153, 163), ((-60, 30, 92), (-20, -10, 70)), True)
make("AnodizedOS-Dark", (46, 47, 52), (24, 24, 28), (10, 10, 13), ((20, 130, 250), (84, 70, 215)), False)
