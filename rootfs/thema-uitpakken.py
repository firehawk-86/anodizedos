#!/usr/bin/python3
"""thema-uitpakken.py THEMEDIR...: put the files of gtk-4.0/gtk.gresource next to it as ordinary files. Packed, the theme got lost as soon as a GTK 4 program asked for dark itself (HandBrake became transparent) and the copy for libadwaita could not be read at all."""
import os, sys
from gi.repository import Gio
for t in sys.argv[1:]:
    d = f"{t}/gtk-4.0"; g = d + "/gtk.gresource"
    if not os.path.exists(g): continue
    r = Gio.Resource.load(g); n = 0; todo = ["/org/gnome/theme/"]
    while todo:
        p = todo.pop()
        for c in r.enumerate_children(p, 0):
            if c.endswith("/"): todo.append(p + c); continue
            o = os.path.join(d, (p + c)[len("/org/gnome/theme/"):]); os.makedirs(os.path.dirname(o), exist_ok=True)
            open(o, "wb").write(r.lookup_data(p + c, 0).get_data().replace(b"resource:///org/gnome/theme/", b"")); n += 1
    os.remove(g); print(os.path.basename(t), n, "files", sum(os.path.getsize(os.path.join(a, f)) for a, _, b in os.walk(d) for f in b) // 1024, "KB")
