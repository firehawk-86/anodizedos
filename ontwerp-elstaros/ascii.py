#!/usr/bin/python3
"""ascii.py FONT OUTDIR: the apple slice as plain ASCII for fastfetch (logo.txt + config.jsonc). Every cell gets the character whose
shape fits the drawing best. Colours are readable on a white and on a black terminal; the flesh stays empty for that reason."""
import sys, os, re, json, math, runpy, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT, OUT = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__))
COLS, ROWS, CW, CH = 38, 19, 12, 24
f = ImageFont.truetype(FONT, 20)
def glyph(c):
    i = Image.new("L", (CW, CH)); ImageDraw.Draw(i).text((CW / 2, CH / 2 + 7), c, font=f, fill=255, anchor="ms"); return np.asarray(i, float) / 255
def blur(a):
    k = np.array([1, 2, 3, 2, 1.]); k /= k.sum(); p = np.pad(a, 2); p = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, k, "same"), 1, p)[2:-2, 2:-2]
W, HH = COLS * CW, ROWS * CH; y, x = np.mgrid[0:HH, 0:W]; k = 90 / (HH / 2 - 2); X, Y = (x - W / 2 + .5) * k, (y - HH / 2 + .5) * k; R = np.hypot(X, Y)
def petals(r0, r1, w):
    m = np.zeros_like(R, bool)
    for a in range(5):
        t = math.radians(72 * a); u = X * math.sin(t) - Y * math.cos(t); v = X * math.cos(t) + Y * math.sin(t); s = np.clip((u - r0) / (r1 - r0), 0, 1); m |= (u > r0) & (u < r1) & (np.abs(v) < w * np.minimum(np.sqrt(s / .3), 1) * np.where(s > .3, np.clip((1 - s) / .7, 0, 1) ** .8, 1))
    return m
skin = (R < 90) & (R > 73); star = petals(3, 66, 15) | (R < 13); seed = petals(18, 47, 8.5); star &= ~seed
SETS = {"skin": "8dbYP\"',.oa8888", "star": ":", "seed": "@"}
G = {s: [(c, blur(glyph(c) > .4)) for c in dict.fromkeys(v)] for s, v in SETS.items()}
dots = {(round(HH / 2 / CH - 61 * math.cos(math.pi * (2 * i + 1) / 10) / k / CH - .5), round(W / 2 / CW + 61 * math.sin(math.pi * (2 * i + 1) / 10) / k / CW - .5)) for i in range(10)}
grid = []
for r in range(ROWS):
    row = []
    for c in range(COLS):
        q = (slice(r * CH, r * CH + CH), slice(c * CW, c * CW + CW)); a, b, d = skin[q].mean(), star[q].mean(), seed[q].mean(); ch, col = " ", 0
        if a > .16:
            t = blur(skin[q].astype(float)); t = t * .8
            ch = "8" if a > .8 else min(G["skin"], key=lambda g: ((g[1] - t) ** 2).mean())[0]; p = ((c / COLS) * .55 + (r / ROWS) * .85) / 1.4; col = 1 + min(3, int(p * 4))
        elif d > .42: ch, col = "@", 6
        elif b + d > .45: ch, col = ":", 5
        elif (r, c) in dots: ch, col = "o", 7
        row.append((ch, col))
    grid.append(row)
# the drawing is symmetric: mirror the left half, with the mirrored characters
M = str.maketrans("dbYP", "bdPY")
for row in grid:
    for c in range(COLS // 2): ch, col = row[c]; o = COLS - 1 - c; row[o] = (ch.translate(M), row[o][1] if row[o][1] and (row[o][1] < 5) == (col < 5) else (0 if ch == " " else col if col > 4 else min(4, col + 1)))
out = []
for row in grid:
    s, cur = "", None
    for ch, col in row:
        if ch != " " and col != cur: s += f"${col}"; cur = col
        s += ch
    out.append(s.rstrip())
while out and not out[-1]: out.pop()
while out and not out[0]: out.pop(0)
os.makedirs(OUT, exist_ok=True); open(OUT + "/logo.txt", "w").write("\n".join(out) + "\n")
j = json.load(open(H + "/../overlay/etc/fastfetch/config.jsonc")); j["logo"]["source"] = "/usr/share/elstaros/logo.txt"; KEY = "#d9541e"
j["logo"]["color"] = {"1": "#f59a1b", "2": "#f4741f", "3": "#e84a2c", "4": "#d3233f", "5": "#d9952f", "6": "#a5603f", "7": "#e8892b"}; j["display"]["color"] = {"keys": KEY, "title": KEY}
json.dump(j, open(OUT + "/config.jsonc", "w"), indent=1); print(re.sub(r"\$\d", "", "\n".join(out)))
