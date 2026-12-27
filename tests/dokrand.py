#!/usr/bin/env python3
"""dokrand.py (in a session, DISPLAY set): does the dock hide when a window really reaches it, or already when only its see-through shadow border does?
Moves a small window with its own title bar down in steps and notes when the dock goes away. From version 20 on that has to be at the edge one can see. About 40 s."""
import gi, re, subprocess, sys, time
gi.require_version("Gtk", "3.0"); from gi.repository import Gtk, GLib
o = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
def dok():
    for i in o("xdotool", "search", "--class", "plank").split():
        g = o("xwininfo", "-id", i); w, h = (int(re.search(k + r": (\d+)", g)[1]) for k in ("Width", "Height"))
        if w > 200 and h > 40 and "IsViewable" in g: return i, int(re.search(r"Absolute upper-left Y:\s+(-?\d+)", g)[1]), h
D, DY, DH = dok(); H = int(re.search(r"Height: (\d+)", o("xwininfo", "-root"))[1])
HOOG = 260; x = sys.argv[1] if len(sys.argv) > 1 else ""   # an X window id: test that one (the browser) in place of a window of our own
if x: subprocess.run(["wmctrl", "-i", "-r", hex(int(x)), "-b", "remove,maximized_vert,maximized_horz"]); time.sleep(3); subprocess.run(["wmctrl", "-i", "-a", hex(int(x))])
else: w = Gtk.Window(title="dokrand"); w.set_titlebar(Gtk.HeaderBar(title="dokrand", show_close_button=True)); w.set_default_size(500, HOOG); w.show_all(); w.present()
def wacht(s):
    t = time.time() + s
    while time.time() < t: Gtk.main_iteration_do(False); time.sleep(.01)
def zichtbaar():   # what the dock's own window holds, whatever lies behind it: 0 when it is away
    r = subprocess.run(["import", "-window", D, "-colorspace", "Gray", "-format", "%[fx:standard_deviation]", "info:"], capture_output=True, text=True).stdout
    return float(r or 0)
wacht(3); x = x or str(w.get_window().get_xid()); ext = [int(n) for n in re.findall(r"\d+", o("xprop", "-id", x, "_GTK_FRAME_EXTENTS").split("=")[-1])]; print("frame", o("xprop", "-id", x, "_NET_FRAME_EXTENTS").strip()); print("border left/right/top/bottom:", ext, " dock window from", DY, "height", DH, "screen", H)
HOOG = int(re.search(r"Height: (\d+)", o("xwininfo", "-id", x))[1]) - ext[2] - ext[3]
def zet(onder):   # visible bottom edge at this height
    subprocess.run(["xdotool", "windowmove", x, "60", str(onder - HOOG - ext[2])]); wacht(1.6); g = o("xwininfo", "-id", x); y = int(re.search(r"Absolute upper-left Y:\s+(-?\d+)", g)[1]); h = int(re.search(r"Height: (\d+)", g)[1]); return y + h - ext[3], y + h
zet(H - 160); weg = None; vorig = open_ = zichtbaar(); print(f"dock in sight: {open_:.4f}")
for b in range(H - 130, H - 20, 8):
    z, r = zet(b); s = zichtbaar(); print(f"seen edge {z}, with border {r}: {s:.4f}", flush=True)
    if s < vorig * .6: weg = (z, r); break
    vorig = s
print("dock went away with the seen edge at", weg and weg[0], "and the border at", weg and weg[1], "of", H)
