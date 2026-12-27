#!/usr/bin/python3
"""maak.py: pictures of the boot menu (GRUB theme) in overlay/usr/share/anodizedos/opstartmenu; theme.txt and menu.cfg there are written by hand, the letters come from letters.sh. Open Firmware gives the G5 only 256 fixed colours (1920x1200, 8 bit), so every picture
is dithered here to the greys and blues of GRUB's own palette: black, #545454, #a8a8a8, #fefefe stand first in that list, which also makes drawing fast.
The perforation fades to black at the edges, so one picture fits every screen: smaller screens show the middle, larger ones have black around it."""
import os, subprocess, io, re, sys, numpy as np
from PIL import Image, ImageDraw
P = os.path.expanduser("~/Work/poweros/"); O = P + "overlay/usr/share/anodizedos/opstartmenu/"; W, H = 1920, 1200
GREY = np.array([0, 0x54, 0xa8, 0xfe], np.float32)
def lin(v): return (v / 255.0) ** 2.2
B = np.array([[0]])
for _ in range(3): B = np.block([[4 * B, 4 * B + 2], [4 * B + 3, 4 * B + 1]])
N = (B + .5) / 64   # a fixed pattern of 8 x 8 points: loose noise looks a little finer but makes the file five times as large, and the firmware of the G5 reads only about 0.35 MB a second
def dither(g):   # grey picture 0..255 -> the four greys, by light and not by number
    h, w = g.shape; n = np.tile(N, (h // 8 + 1, w // 8 + 1))[:h, :w]; L = lin(g); T = lin(GREY); i = np.clip(np.searchsorted(T, L, "right") - 1, 0, 2); t = (L - T[i]) / (T[i + 1] - T[i]); return GREY[i + (t > n)].astype(np.uint8)
def save(a, name):   # GRUB reads only 8 or 16 bits a point
    im = Image.fromarray(np.searchsorted(GREY, a).astype(np.uint8), "P"); im.putpalette([0, 0, 0, 84, 84, 84, 168, 168, 168, 254, 254, 254] + [0] * 756); im.save(O + name, compress_level=9)
def svg(f, s): return Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(s), "-h", str(s), f], capture_output=True, check=True).stdout)).convert("RGBA")
def back():
    b = np.asarray(Image.open(P + "ontwerp-anodizedos/uit/achtergrond/Perforated-Dark.jpg").convert("L").resize((W, H), Image.LANCZOS), np.float32)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - W / 2) / (W * .62), (y - H * .46) / (H * .74)); v = np.clip(1 - d, 0, 1); v = v * v * (3 - 2 * v)
    g = np.clip((b * 2.1 * v - 16) * 1.12, 0, 190); logo = Image.open(P + "overlay/usr/share/plymouth/themes/anodizedos/logo0.png").convert("RGBA")
    full = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA"); LG = Image.open(P + "overlay/usr/share/plymouth/themes/anodizedos/logo5.png").convert("RGBA")
    # the logo stands where the boot splash puts it: middle at 42% of the height
    sh = Image.new("L", (W, H)); ImageDraw.Draw(sh).ellipse((W / 2 - 190, H * .42 - 190, W / 2 + 190, H * .42 + 190), fill=235); ImageDraw.Draw(sh).rounded_rectangle((W / 2 - 400, H * .42 + 100, W / 2 + 400, H * .42 + 660), 60, fill=255); from PIL import ImageFilter; sh = sh.filter(ImageFilter.GaussianBlur(46)); full.paste((0, 0, 0, 255), (0, 0), sh)
    full.alpha_composite(LG, (W // 2 - LG.width // 2, round(H * .42) - LG.height // 2)); save(dither(np.asarray(full.convert("L"), np.float32)), "achter.png")
def hole(k, lit):   # one hole of the case, for the ring that counts down
    q = 4; s = 18; i = Image.new("L", (s * q, s * q)); d = ImageDraw.Draw(i); d.ellipse((q, q, s * q - q, s * q - q), fill=84); d.ellipse((2 * q, 2 * q, s * q - 2 * q, s * q - 2 * q), fill=lit); i = i.resize((s, s), Image.LANCZOS); return i
def pill(w, h, r, c, name, show=255):   # the bar behind the chosen line, cut in nine parts by GRUB; colours straight from the palette, so nothing is dithered
    q = 4; i = Image.new("L", (w * q, h * q)); ImageDraw.Draw(i).rounded_rectangle((0, 0, w * q - 1, h * q - 1), r * q, fill=255); i = np.asarray(i.resize((w, h), Image.LANCZOS)) > 127
    a = np.zeros((h, w, 4), np.uint8); a[..., :3] = c; a[..., 3] = i * show; im = Image.fromarray(a); xs, ys = (0, 24, w - 24, w), (0, r, h - r, h)   # wide ends: that is also the space before the words
    for y, row in enumerate(("nw n ne", "w c e", "sw s se")):
        for x, n in enumerate(row.split()): im.crop((xs[x], ys[y], xs[x + 1], ys[y + 1])).save(f"{O}{name}_{n}.png")
back(); pill(96, 52, 12, (0x24, 0x6C, 0xAA), "keuze"); pill(96, 52, 12, (0, 0, 0), "rust", 0)   # rust: an unseen bar behind the other lines, or GRUB puts them 12 points higher
D = lambda v: Image.fromarray(dither(np.asarray(v, np.float32)))
for n, lit in (("aan", 254), ("uit", 0)):
    i = hole(0, lit); m = Image.new("L", i.size); ImageDraw.Draw(m).ellipse((0, 0, i.width - 1, i.height - 1), fill=255); o = Image.merge("RGBA", (*[D(i)] * 3, m.point(lambda v: 255 * (v > 127)))); o.save(O + f"gat-{n}.png")
Image.new("RGBA", (330, 330), (0, 0, 0, 0)).save(O + "leeg.png")
