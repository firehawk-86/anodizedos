#!/usr/bin/python3
# paginas.py: do all pages of Settings which open inside its window (X-XfcePluggable) really arrive there? Run in the session of the test Mac: DISPLAY=:0 python3 paginas.py
# 2026-12-28: the page Desktop never came. It read the number of the window as 32 bits into a 64-bit variable; on a big-endian machine that gives 0.
import gi, glob, os, subprocess, sys, time
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib
todo = []
seen = set(["blueman-adapters.desktop"])   # needs a Bluetooth adapter, or it stops by itself
for f in sorted(glob.glob("/usr/local/share/applications/*.desktop")) + sorted(glob.glob("/usr/share/applications/*.desktop")):   # ours go first
    if os.path.basename(f) in seen: continue
    seen.add(os.path.basename(f)); k = GLib.KeyFile()
    try: k.load_from_file(f, 0)
    except GLib.Error: continue
    try:
        if k.get_boolean("Desktop Entry", "X-XfcePluggable"): todo.append((os.path.basename(f), k.get_string("Desktop Entry", "Exec").split(" %")[0]))
    except GLib.Error: pass
good, busy, bad, LIMIT = [], {}, [], int(sys.argv[1]) if len(sys.argv) > 1 else 25
def start():
    while todo and len(busy) < 4:
        name, cmd = todo.pop(0); w = Gtk.Window(type=Gtk.WindowType.TOPLEVEL); w.set_default_size(300, 200); s = Gtk.Socket(); w.add(s); w.show_all()
        p = subprocess.Popen(cmd.split() + ["--socket-id=%d" % s.get_id()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        busy[name] = (w, p, time.time()); s.connect("plug-added", lambda s, n=name: GLib.timeout_add(300, done, n, True)); s.connect("plug-removed", lambda s: True)
def done(name, ok):
    if name in busy:
        w, p, t = busy.pop(name); (good if ok else bad).append(name); print("%-5s %4.1f s  %s" % ("ok" if ok else "FAIL", time.time() - t, name), flush=True); p.terminate(); w.destroy(); start()
    return False
def look():
    for n, (w, p, t) in list(busy.items()):
        if time.time() - t > LIMIT: done(n, False)
    if not busy and not todo: Gtk.main_quit()
    return True
GLib.idle_add(start); GLib.timeout_add(500, look); Gtk.main()
print("%s pages: %d of %d open inside Settings" % ("good" if not bad else "FAIL", len(good), len(good) + len(bad))); sys.exit(bool(bad))
