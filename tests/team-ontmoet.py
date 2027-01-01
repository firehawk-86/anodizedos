#!/usr/bin/python3
"""team-ontmoet.py OUT SECOND... : (called by team-ontmoet.sh, on a hidden screen) goes through the film of team-ontmoet picture by picture with a clock of its own. Saves OUT-SECOND.png, and checks that a picture made from only the changes
is the same as one drawn completely. Then the film in real time: how long a picture takes, with the X server ready; and the memory"""
import importlib.machinery, importlib.util, os, subprocess, sys, time
t0 = time.monotonic(); p = "/usr/lib/anodizedos/team-ontmoet"; l = importlib.machinery.SourceFileLoader("ontmoet", p); m = importlib.util.module_from_spec(importlib.util.spec_from_loader("ontmoet", l)); l.exec_module(m); Gtk, Gdk = m.Gtk, m.Gdk
geh = lambda pid, w: sum(int(x.split()[1]) for x in open(f"/proc/{pid}/status") if x.split(":")[0] in w) // 1024; xv = subprocess.run(["pgrep", "Xvfb"], capture_output=True, text=True).stdout.split()[0]
uit, sec = sys.argv[1], [float(x) for x in sys.argv[2:]]; _, kaart, _, naam, zin = m.team.wie(); t1 = time.monotonic(); xv0 = geh(xv, ('RssAnon',)); w = m.Ontmoeting(kaart, naam, zin.split(". ", 1)[-1]); t2 = time.monotonic(); echt = m.klok; nu = [0]; m.klok = lambda: nu[0]; w.tik = lambda: False; fout = 0
w.show(); w.present(); eind = time.monotonic() + 1.5
while time.monotonic() < eind: Gtk.main_iteration_do(False); time.sleep(.005)
root = Gdk.get_default_root_window(); W, H = root.get_width(), root.get_height(); beeld = lambda: Gdk.pixbuf_get_from_window(w.gw, 0, 0, w.W, w.H)
assert w.t0 == 0, "the window did not open"; r = w.gw.get_origin(); print(f"{kaart}: window {w.gw.get_width()}x{w.gw.get_height()} at {r.x},{r.y} of {W}x{H}; ready in {t1 - t0:.2f} + {t2 - t1:.2f} s")
stappen = sorted({round(i / 30, 4) for i in range(300)} | set(sec)); licht = []
for x in stappen:
    nu[0] = x; m.Ontmoeting.tik(w)
    if x < 5: k = beeld().scale_simple(32, 32, 2); q = k.get_pixels(); licht.append((x, sum(sum((.21, .72, .07)[j] * (q[y * k.get_rowstride() + 3 * i + j] / 255) ** 2.2 for j in range(3)) for y in range(32) for i in range(32)) / 1024))
    if x in sec:
        a = beeld(); a.savev(f"{uit}-{x:05.2f}.png", "png", [], []); w.stand = w.deel = None; m.Ontmoeting.tik(w); b = beeld()
        if a.get_pixels() != b.get_pixels(): fout = 1; b.savev(f"{uit}-{x:05.2f}-heel.png", "png", [], []); print(f"WRONG: {x} s: only the changes give another picture than all of it")
if not fout: print("good: drawn in parts = drawn completely, at", len(sec), "moments")
flits = [x for i, (x, a) in enumerate(licht[1:], 1) if a > 1.12 * licht[i - 1][1] and x > .1]; flits = [x for i, x in enumerate(flits) if not i or x - flits[i - 1] > .1]; veel = max(sum(a <= x < a + 1 for x in flits) for a in flits)   # moments at which the screen becomes lighter at once
print("good" if veel <= 2 and len(flits) > 5 else "WRONG", "- light flashes at", *flits, "s: at most", veel, "in a second"); fout |= veel > 2
m.klok = echt; w.t0 = echt(); w.stand = w.deel = None; d = []
while (x := echt() - w.t0) < m.EIND - .1: a = time.monotonic(); m.Ontmoeting.tik(w); b = time.monotonic(); d.append((b - a, x)); Gtk.main_iteration_do(False); time.sleep(max(0, 1 / 30 - (b - a)))
f = lambda a, b: sorted(q * 1000 for q, x in d if a <= x < b) or [0]
for n, a, b in (("threat", .1, 1.8), ("letters", 1.8, 4), ("light on", 4, 4.5), ("moves aside", 4.5, 5), ("name", 5, 9.9)): q = f(a, b); print(f"  {n:12} {len(q):3} pictures, middle {q[len(q) // 2]:5.2f} ms, longest {q[-1]:5.2f} ms")
print(f"  memory: program {geh(os.getpid(), ('RssAnon', 'RssFile'))} MB, X server {geh(xv, ('RssAnon',)) - xv0} MB more than before, shared between them {geh(os.getpid(), ('RssShmem',))} MB"); w.destroy(); sys.exit(fout)
