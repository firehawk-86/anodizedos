#!/usr/bin/python3
"""proef.py SVGDIR SCRATCH OUTDIR: AnodizedOS on real screenshots, with its own wallpapers. MOCK-UP. Uses ../ontwerp-elstaros/proef.py for the windows and the dock."""
import sys, os, re, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); V0, S, O = sys.argv[1:4]; tmp = S + "/an-tmp"; os.makedirs(tmp, exist_ok=True)
src = open(H + "/../ontwerp-elstaros/proef.py").read().replace("ElstarOS", "AnodizedOS").replace('S + "/oud-licht.png"', 'O + "/oud.png"'); g = {"__name__": "x"}; sys.argv = ["proef.py", V0, S, tmp]; exec(compile(src, "proef", "exec"), g)
from PIL import Image, ImageDraw, ImageFilter
F, put, text, blend = (g[k] for k in ("F", "put", "text", "blend"))
sys.path.insert(0, H); import balk
def desk(mode, box, app, label):
    dark = mode == "donker"; g["V"] = f"{V0}/{mode}"; ink = "#f5f5f7" if dark else "#1d1d1f"
    os.makedirs(S + "/symtmp", exist_ok=True); open(S + "/symtmp/anod.svg", "w").write(open(f"{V0}/{mode}/merk/elstaros-symbolic.svg").read().replace("#2e3436", "#1d1d1f"))
    W = f"{H}/uit/achtergrond/Perforated-{'Dark' if dark else 'Light'}.jpg"; wall = Image.open(W).convert("RGB").resize((1280, 800), Image.LANCZOS); im = balk.bar(W, dark, app, "anod")
    win = Image.open(f"{tmp}/proef-{mode}.png").convert("RGB").crop(box); m = Image.new("L", (win.width * 4, win.height * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1 + (0 if dark else 60)), 44, fill=255); m = m.resize(win.size, Image.LANCZOS)
    a = np.asarray(win, float); k = (a[..., 2] - a[..., 0] > 40)[..., None]; l = (a @ [.299, .587, .114])[..., None]; steel = np.array([43, 104, 176.]) * np.clip(l / 95, .3, 1.15)   # blue selection and buttons become anodised blue
    white = np.clip((a.min(-1, keepdims=True) - 10) / 245, 0, 1) * (a.min(-1, keepdims=True) > 60); a = np.where(k, steel * (1 - white) + 255 * white, a); win = Image.fromarray(a.clip(0, 255).astype("uint8"))
    im.paste(win, box[:2], m)
    items = g["DOCK"][:-1] + (["places/user-trash-full"] if dark else ["places/user-trash", "apps/elstaros"]); g["dock"](im, wall, items, 233, 980 if dark else 1047, 271, (25, 25, 25) if dark else (209, 209, 209), 188 if dark else 150)
    put(im, f"{V0}/{mode}/apps/elstaros.svg", 1208, 80, 56); c = "#fff" if dark else "#1d1d1f"
    w = max(ImageDraw.Draw(im).textlength(l, font=F("SemiBold", 13.4)) for l in label)   # a soft plate behind the name: it stays readable on the holes
    blend(im, im.copy(), (round(1208 - w / 2 - 8), 115, round(1208 + w / 2 + 8), 115 + 17 * len(label) + 5), (24, 25, 28) if dark else (244, 245, 247), 190 if dark else 205, 7)
    for k, l in enumerate(label): text(im, 1208, 126 + 17 * k, l, F("SemiBold", 13.4), c, "mm")
    im.save(f"{O}/bureaublad-{mode}.png"); return im
if __name__ != "y": desk("licht", (361, 134, 921, 721), "AnodizedOS", ("Install", "AnodizedOS")); desk("donker", (401, 194, 883, 661), "Verbind met server", ("Installeer", "AnodizedOS"))
