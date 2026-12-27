#!/usr/bin/python3
"""bewaar.py RENDERS OUTDIR: the 16 bit renders as JPEG wallpapers with a name people understand. A trace of grain (less than one step of 255) breaks the bands that 8 bits give in a smooth surface."""
import sys, os, io, subprocess, numpy as np
from PIL import Image
IN, OUT = sys.argv[1:3]; NAMES = {"fold": "Folded", "macro": "Close-Up", "chips": "Samples", "case": "Edge"}; ONE = {"glow-dark": "Lit-Blue", "ember-dark": "Lit-Copper", "red-dark": "Edge-Red", "blue-dark": "Edge-Blue"}; rng = np.random.default_rng(5)
for f in sorted(os.listdir(IN)):
    if not f.endswith(".png"): continue
    k = f[:-4]; n = ONE.get(k) or NAMES[k.split("-")[0]] + "-" + k.split("-")[1].title(); raw = subprocess.run(["magick", f"{IN}/{f}", "-depth", "16", "-endian", "LSB", "RGB:-"], capture_output=True, check=True).stdout; w, h = Image.open(f"{IN}/{f}").size
    a = np.frombuffer(raw, "<u2").reshape(h, w, 3).astype(np.float32) / 257; g = rng.normal(0, .85, (h, w, 1)).astype(np.float32) + rng.normal(0, .35, (h, w, 3)).astype(np.float32)
    Image.fromarray(np.clip(a + g + .5, 0, 255).astype(np.uint8)).save(f"{OUT}/{n}.jpg", quality=91, subsampling=0, optimize=True, progressive=False); print(n, w, h, os.path.getsize(f"{OUT}/{n}.jpg") // 1024, "KB")
