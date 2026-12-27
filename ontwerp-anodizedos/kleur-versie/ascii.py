#!/usr/bin/python3
"""ascii.py FONT OUTDIR: the A part as plain ASCII for fastfetch (mock-up)."""
import sys, re, json, io, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
import iconen as I
FONT, OUT = sys.argv[1:3]; COLS, ROWS, CW, CH = 40, 19, 12, 24; f = ImageFont.truetype(FONT, 20)
def glyph(c): i = Image.new("L", (CW, CH)); ImageDraw.Draw(i).text((CW / 2, CH / 2 + 7), c, font=f, fill=255, anchor="ms"); return np.asarray(i, float) / 255
def blur(a):
    k = np.array([1, 2, 3, 2, 1.]); k /= k.sum(); p = np.pad(a, 2); p = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, k, "same"), 1, p)[2:-2, 2:-2]
s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="42 48 172 160" width="%d" height="%d" preserveAspectRatio="none">' % (COLS * CW, ROWS * CH) + I.part("#fff", shade=False) + "</svg>"
m = np.asarray(Image.open(io.BytesIO(subprocess.run(["rsvg-convert"], input=s.encode(), capture_output=True, check=True).stdout)).convert("RGBA"), float)[..., 3] / 255
G = [(c, blur(glyph(c) > .4)) for c in "8dbYP\"',.oa"]; out = []
for r in range(ROWS):
    row = []
    for c in range(COLS // 2):
        q = m[r * CH:r * CH + CH, c * CW:c * CW + CW]; a = q.mean(); row.append(" " if a < .16 else "8" if a > .82 else min(G, key=lambda g: ((g[1] - blur(q) * .8) ** 2).mean())[0])
    row += [ch.translate(str.maketrans("dbYP", "bdPY")) for ch in reversed(row)]; t, cur = "", None
    for c, ch in enumerate(row):
        X, Y = 42 + (c + .5) / COLS * 172, 48 + (r + .5) / ROWS * 160; p = ((X - 72) * 78 + (Y - 208) * -154) / (78 ** 2 + 154 ** 2); col = 1 + min(5, max(0, int(p * 6)))
        if ch != " " and col != cur: t += f"${col}"; cur = col
        t += ch
    out.append(t.rstrip())
while not out[-1]: out.pop()
while not out[0]: out.pop(0)
open(OUT + "/logo.txt", "w").write("\n".join(out) + "\n"); j = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../overlay/etc/fastfetch/config.jsonc")); j["logo"]["source"] = "/usr/share/anodizedos/logo.txt"; KEY = "#c9459a"
j["logo"]["color"] = dict(zip("123456", ("#e09f1f", "#e2683a", "#cf3d92", "#8450e0", "#2f82ee", "#12a898"))); j["display"]["color"] = {"keys": KEY, "title": KEY}
json.dump(j, open(OUT + "/config.jsonc", "w"), indent=1); print(re.sub(r"\$\d", "", "\n".join(out)))
