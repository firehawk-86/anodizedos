#!/usr/bin/python3
"""opstart.py OUTDIR: Plymouth boot screen for ElstarOS. The apple slice in colour on black; its five seeds light up one after the other while the Mac starts."""
import sys, os, runpy, subprocess, shutil, tempfile
OUT = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); OLD = H + "/../overlay/usr/share/plymouth/themes/poweros"; os.makedirs(OUT, exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    sys.argv = ["iconen.py", t, "warm", "donker", "ster"]; g = runpy.run_path(H + "/iconen.py"); dot, petal, star, ring = (g[k] for k in ("dot", "petal", "star", "ring"))
    for n in range(6):
        seeds = "".join(f'<path transform="rotate({k*72})" d="{petal(17, 47, 10)}" fill="{"#5a2820" if k < n else "#e9b661"}"/>' for k in range(5))
        s = f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="-95 -95 190 190"><defs>{g["SKIN"]}</defs>' + dot(0, 0, 90, "url(#skin)") + dot(0, 0, 74, "url(#flesh)") + star(0, 0, 5, 67, 21, "#f7cd82") + dot(0, 0, 9, "#f7cd82") + seeds + ring(0, 0, 57, 3.7, "#ef9a35") + "</svg>"
        subprocess.run(["rsvg-convert", "-o", f"{OUT}/logo{n}.png"], input=s.encode(), check=True)
for f in ("track.png", "bar.png"): shutil.copy(f"{OLD}/{f}", OUT)
s = open(OLD + "/poweros.script").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
sub('logo.image = Image("logo.png");', 'for (i = 0; i < 6; i++) seeds[i] = Image("logo" + i + ".png");\nlogo.image = seeds[0];')
sub("shown = 0;", "shown = 0; lit = 0;")
sub("if (p > shown) shown = p;", "if (p > shown) shown = p; n = Math.Int(shown * 6); if (n > 5) n = 5; if (n > lit) { lit = n; logo.sprite.SetImage(seeds[n]); }")
sub("fun quit() {", "fun quit() { logo.sprite.SetImage(seeds[5]);")
open(OUT + "/elstaros.script", "w").write(s)
D = "/usr/share/plymouth/themes/elstaros"; open(OUT + "/elstaros.plymouth", "w").write(f"[Plymouth Theme]\nName=ElstarOS\nDescription=ElstarOS boot screen\nModuleName=script\n\n[script]\nImageDir={D}\nScriptFile={D}/elstaros.script\n")
