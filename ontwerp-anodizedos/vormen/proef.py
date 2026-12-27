#!/usr/bin/python3
"""proef.py SVGDIR SCRATCH OUTDIR: put the new icons, name and mark on real screenshots of the running system, at real size."""
import os, sys, subprocess, io
from PIL import Image, ImageDraw, ImageFont
V, S, O = sys.argv[1:4]; LV, DV = V + "/licht", V + "/donker"; V = LV; R = os.path.expanduser("~/Work/poweros"); WS = R + "/build/themeout/icons/WhiteSur"
F = lambda w, s: ImageFont.truetype(f"{S}/inter/usr/share/fonts/opentype/inter/Inter-{w}.otf", s)
def icon(f, n): return Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(n), "-h", str(n), f], capture_output=True, check=True).stdout)).convert("RGBA")
def put(im, f, cx, cy, n): i = icon(f, n); im.paste(i, (round(cx - n / 2), round(cy - n / 2)), i)
def blend(im, wall, box, col, a, r=0):
    w = wall.crop(box); m = Image.new("L", w.size, 0)
    if r: b = Image.new("L", (w.width * 4, w.height * 4), 0); ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), r * 4, fill=a); m = b.resize(w.size, Image.LANCZOS)
    else: m.paste(a, (0, 0, *w.size))
    w.paste(Image.new("RGB", w.size, col), (0, 0), m); im.paste(w, box[:2])
def text(im, x, y, t, f, c, a="lm"): ImageDraw.Draw(im).text((x, y), t, font=f, fill=c, anchor=a)
DOCK = ["apps/file-manager", "apps/view-app-grid", "*apps/scalable/firefox", "*apps/scalable/vlc", "*apps/scalable/mpv", "*apps/scalable/libreoffice-startcenter", "apps/org.xfce.ristretto", "apps/terminal", "apps/utilities-system-monitor", "apps/preferences-system", "places/user-trash"]
path = lambda n: f"{WS}/{n[1:]}.svg" if n[0] == "*" else f"{V}/{n}.svg"
def dock(im, wall, items, x0, x1, first, col, a):
    im.paste(wall.crop((x0 - 60, 724, x1 + 60, 800)), (x0 - 60, 724)); blend(im, wall, (x0, 728, x1, 800), col, a, 23)
    for k, n in enumerate(items): put(im, path(n), first + k * 67, 764, 52)
def bar(im, wall, label, col, a, ink):
    blend(im, wall, (0, 0, 180, 26), col, a); s = open(V + "/merk/anodizedos-symbolic.svg").read().replace("#2e3436", ink); p = S + "/sym.svg"; open(p, "w").write(s); put(im, p, 9, 13, 16); text(im, 25, 12.5, label, F("Medium", 13.4), ink)

wl, wd = Image.open(S + "/wl.png").convert("RGB"), Image.open(S + "/wd.png").convert("RGB")
# light: the first screen
a = Image.open(R + "/tests/run/nu-stick.png").convert("RGB"); n = a.copy(); d = ImageDraw.Draw(n)
dock(n, wl, DOCK + ["apps/anodizedos"], 233, 1047, 271, (209, 209, 209), 150); bar(n, wl, "AnodizedOS", (245, 245, 247), 184, "#1d1d1f")
n.paste(wl.crop((1140, 36, 1276, 130)), (1140, 36)); put(n, path("apps/anodizedos"), 1208, 69, 56); text(n, 1208, 116, "Install AnodizedOS", F("Medium", 13.4), "#1c3a4a", "mm"); text(n, 1208, 115, "Install AnodizedOS", F("Medium", 13.4), "#fff", "mm")
d.rectangle((560, 137, 760, 157), fill="#fff"); text(n, 661, 146, "AnodizedOS", F("Bold", 13.4), "#6b6b6b", "mm")
d.rectangle((590, 182, 692, 284), fill="#f5f5f5"); put(n, path("apps/anodizedos"), 641, 233, 96)
d.rectangle((500, 288, 790, 318), fill="#f5f5f5"); text(n, 641, 303, "Welcome to AnodizedOS", F("Bold", 22), "#242424", "mm")
d.rectangle((386, 357, 895, 393), fill="#0a6cf0"); text(n, 402, 375, "English (US)", F("Medium", 13.4), "#fff")
d.rectangle((386, 394, 895, 430), fill="#f5f5f5"); text(n, 402, 412, "English (UK)", F("Regular", 13.4), "#242424")
cur = a.crop((638, 398, 654, 420)); m = cur.convert("L").point(lambda v: 255 if v < 120 else 0); n.paste(cur, (638, 398), m)
d.rectangle((440, 634, 850, 660), fill="#f5f5f5"); text(n, 641, 646, "Trying AnodizedOS does not change anything on this Mac.", F("Regular", 13.4), "#636363", "mm")
d.rectangle((430, 670, 590, 689), fill="#fff"); text(n, 510, 679, "Try AnodizedOS", F("Medium", 13.4), "#242424", "mm")
c = n.getpixel((700, 679)); d.rectangle((700, 670, 850, 689), fill=c); text(n, 771, 679, "Install AnodizedOS", F("Medium", 13.4), "#fff", "mm")
n.save(O + "/proef-licht.png"); a.save(S + "/oud-licht.png")
# dark: dock with a full bin
V = DV; b = Image.open(R + "/tests/run/v1.png").convert("RGB"); print("donker", b.size, b.getpixel((300, 13)), wd.getpixel((300, 13)))
q = b.copy(); items = DOCK[:-1] + ["places/user-trash-full"]; bar(q, wd, "Verbind met server", (3, 0, 0), 38, "#f5f5f7")
print("dock", [b.getpixel((x, 764)) for x in range(228, 262, 4)])
dock(q, wd, items, 233, 980, 271, (25, 25, 25), 188)
q.paste(wd.crop((1140, 150, 1276, 290)), (1140, 150)); put(q, path("apps/anodizedos"), 1208, 196, 56); text(q, 1208, 242, "Installeer", F("Medium", 13.4), "#fff", "mm"); text(q, 1208, 259, "AnodizedOS", F("Medium", 13.4), "#fff", "mm"); q.save(O + "/proef-donker.png")
