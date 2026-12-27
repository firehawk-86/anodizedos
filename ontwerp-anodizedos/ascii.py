#!/usr/bin/python3
"""ascii.py FONT OUTDIR: the A part as plain ASCII for fastfetch (mock-up)."""
import sys, re, json, io, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
import iconen as I
FONT, OUT = sys.argv[1:3]; COLS, ROWS, CW, CH = 40, 19, 12, 24; f = ImageFont.truetype(FONT, 20)
def glyph(c): i = Image.new("L", (CW, CH)); ImageDraw.Draw(i).text((CW / 2, CH / 2 + 7), c, font=f, fill=255, anchor="ms"); return np.asarray(i, float) / 255
def blur(a):
    k = np.array([1, 2, 3, 2, 1.]); k /= k.sum(); p = np.pad(a, 2); p = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, k, "same"), 1, p)[2:-2, 2:-2]
s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="41 46 174 164" width="%d" height="%d" preserveAspectRatio="none">' % (COLS * CW, ROWS * CH) + f'<path fill-rule="evenodd" d="{I.A}{I.TRI}"/>' + "</svg>"
m = np.asarray(Image.open(io.BytesIO(subprocess.run(["rsvg-convert"], input=s.encode(), capture_output=True, check=True).stdout)).convert("RGBA"), float)[..., 3] / 255
G = [(c, blur(glyph(c) > .4)) for c in "8dbYP\"',.oa"]; out = []
for r in range(ROWS):
    row = []
    for c in range(COLS):
        q = m[r * CH:r * CH + CH, c * CW:c * CW + CW]; a = q.mean(); row.append(" " if a < .16 else "8" if a > .82 else min(G, key=lambda g: ((g[1] - blur(q) * .8) ** 2).mean())[0])
    if not I.TRI: row = row[:COLS // 2] + [ch.translate(str.maketrans("dbYP", "bdPY")) for ch in reversed(row[:COLS // 2])]   # symmetric mark
    t, cur = "", None
    for c, ch in enumerate(row):
        y = 46 + (r + .5) / ROWS * 164; x = 41 + (c + .5) / COLS * 174; col = 1 if c < COLS // 2 or (I.TRI and y > 138 and x < 128 + (y - 108) * .392) else 2
        if ch != " " and col != cur: t += f"${col}"; cur = col
        t += ch
    out.append(t.rstrip())
while not out[-1]: out.pop()
while not out[0]: out.pop(0)
open(OUT + "/logo.txt", "w").write("\n".join(out) + "\n"); j = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../overlay/etc/fastfetch/config.jsonc")); j["logo"]["source"] = "/usr/share/anodizedos/logo.txt"; KEY = "#64819d"
j["logo"]["color"] = {"1": "default", "2": "#75869a"}; j["display"]["color"] = {"keys": KEY, "title": KEY}
json.dump(j, open(OUT + "/config.jsonc", "w"), indent=1); print(re.sub(r"\$\d", "", "\n".join(out)))
