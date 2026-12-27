#!/usr/bin/python3
"""miniaturen.py: small pictures of our wallpapers, exactly as the Mac itself would make them (freedesktop thumbnails, "large", 256 points), so that the window
for choosing one does not have to read all the big pictures first: 11 s of work on a G5. Result: usr/share/anodizedos/miniaturen/ in overlay (and in overlay-prive). The date of the picture is part
of it: run this again after changing a wallpaper (tests/beeldcheck.sh looks whether it still fits). anodizedos-sessie puts them in the user's own folder after logging in."""
import hashlib, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, PngImagePlugin
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")); D = "/usr/share/backgrounds/anodizedos"; M = "/usr/share/anodizedos/miniaturen"
def maak(b, n):
    p = b + D + "/" + n; u = "file://" + D + "/" + n; o = hashlib.md5(u.encode()).hexdigest() + ".png"
    t = PngImagePlugin.PngInfo(); t.add_text("Thumb::URI", u); t.add_text("Thumb::MTime", "%d.000000" % int(os.stat(p).st_mtime))
    i = Image.open(p).convert("RGB"); i.thumbnail((256, 256), Image.LANCZOS)
    i.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(b + M + "/" + o, optimize=True, pnginfo=t); return o
for b in (W + "/overlay", W + "/overlay-prive"):   # the second one only for the owner's own version
    if not os.path.isdir(b + D): continue
    os.makedirs(b + M, exist_ok=True); N = sorted(n for n in os.listdir(b + D) if n.endswith(".jpg"))
    with ThreadPoolExecutor(6) as e: goed = set(e.map(lambda n: maak(b, n), N))
    for f in os.listdir(b + M):
        if f not in goed: os.remove(b + M + "/" + f)
    print(os.path.basename(b), len(goed), "small pictures,", sum(os.path.getsize(b + M + "/" + f) for f in goed) // 1024, "KB")
