#!/usr/bin/python3
"""kleur.py THEMES OUT: the bright blue of the WhiteSur GTK 3 themes becomes the anodised blue of AnodizedOS (#0860f2 -> #2b68b0) in the style sheets and the pictures (switches, ticks).
Only colours change, not one rule more or less, so the gain of lichter.py stays. Writes OUT/<theme>/gtk-3.0/gtk.gresource. A second run changes nothing."""
import colorsys, io, os, re, subprocess, sys, tempfile
from gi.repository import Gio
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]; LO, HI = 208 / 360, 226 / 360   # hue of the accent; Google's indigo and the purple stay
def new(r, g, b):  # 0..1
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if not (LO <= h <= HI and s > .62 and .12 < l < .97): return None
    return colorsys.hls_to_rgb(212.5 / 360, l * .876 if l < .5 else 1 - (1 - l) * 1.124, s * .65)
def css(t):
    n = [0]
    def hexa(m):
        c = new(*(int(m[0][i:i + 2], 16) / 255 for i in (1, 3, 5)))
        if c is None: return m[0]
        n[0] += 1; return "#%02x%02x%02x" % tuple(round(x * 255) for x in c)
    def rgba(m):
        c = new(*(float(x) / 255 for x in m[2].split(",")))
        if c is None: return m[0]
        n[0] += 1; return m[1] + ", ".join(str(round(x * 255)) for x in c) + m[3]
    t = re.sub(r"#[0-9a-fA-F]{6}\b", hexa, t); t = re.sub(r"(rgba?\()(\s*\d+\s*,\s*\d+\s*,\s*\d+)(\s*[,)])", rgba, t); return t, n[0]
def png(b):
    im = Image.open(io.BytesIO(b)); a = np.array(im.convert("RGBA")); u, k = np.unique(a[..., :3].reshape(-1, 3), axis=0, return_inverse=True); v = u.copy(); n = 0
    for i, c in enumerate(u):
        q = new(*(c / 255))
        if q: v[i] = [round(x * 255) for x in q]; n += 1
    if not n: return b, 0
    a[..., :3] = v[k.reshape(-1)].reshape(a[..., :3].shape); o = io.BytesIO(); Image.fromarray(a).save(o, "PNG", optimize=True); return o.getvalue(), 1
for th in sorted(os.listdir(src)):
    f = f"{src}/{th}/gtk-3.0/gtk.gresource"
    if not os.path.exists(f): continue
    r = Gio.Resource.load(f); tmp = tempfile.mkdtemp(); lines = []; n = [0, 0]
    def walk(p):
        for c in r.enumerate_children(p, 0):
            if c.endswith("/"): walk(p + c); continue
            b = r.lookup_data(p + c, 0).get_data(); fl = r.get_info(p + c, 0)[2]
            if c.endswith((".css", ".svg")): t, k = css(b.decode()); b = t.encode(); n[0] += k
            elif c.endswith(".png"): b, k = png(b); n[1] += k
            os.makedirs(tmp + p, exist_ok=True); open(tmp + p + c, "wb").write(b); lines.append((p, c, fl & 1))
    walk("/"); x = '<?xml version="1.0" encoding="UTF-8"?>\n<gresources>\n'
    for p, c, z in lines: x += f' <gresource prefix="{p}"><file alias="{c}"{" compressed=" + chr(34) + "true" + chr(34) if z else ""}>{(p + c)[1:]}</file></gresource>\n'
    open(tmp + "/t.xml", "w").write(x + "</gresources>\n"); os.makedirs(f"{out}/{th}/gtk-3.0", exist_ok=True); g = f"{out}/{th}/gtk-3.0/gtk.gresource"; a = os.path.getsize(f)
    subprocess.run(["glib-compile-resources", "--sourcedir=" + tmp, "--target=" + g, tmp + "/t.xml"], check=True); print(f"{th}: {n[0]} colours, {n[1]} pictures, {len(lines)} files, {a} -> {os.path.getsize(g)} bytes")
