#!/usr/bin/python3
"""apple-weg.py ICONS: take the pictures that copy Apple's own marks (Apple logo, Safari, App Store, iCloud, Finder, iPod, iPhone, iMac) out of the WhiteSur icon themes in the system, with every name that points to them.
Our own theme (AnodizedOS-*) comes first anyway; for the rest GTK takes the next theme (hicolor, breeze, Adwaita). Prints how many went and what now points to nothing."""
import os, re, sys
I = sys.argv[1]; REAL = re.compile(r"/(start-here[^/]*|distributor-logo(-symbolic|-mac[^/]*)?|[^/]*app-?store[^/]*|safari|[^/]*icloud[^/]*|web-browser(-symbolic)?|system-file-manager(-symbolic)?|[^/]*finder-symbolic|softwarecenter[^/]*|software-(center|store)[^/]*|system-software-(install|update)|org\.gnome\.Software|computer|computer-apple[^/]*|multimedia-player|multimedia-player-(apple|ipod|touch)[^/]*|phone|phone-(apple|iphone)[^/]*|folder-apple(-symbolic)?|tapple)\.svg$", re.I)
KEEP = re.compile(r"/(devices)/(16|22|24|32|symbolic)/(computer|multimedia-player|phone)(-symbolic)?\.svg$")   # plain line drawings, except the apple in a square below
F = [os.path.join(d, f) for t in sorted(os.listdir(I)) if t.startswith("WhiteSur") and "cursors" not in t for d, _, fs in os.walk(f"{I}/{t}") for f in fs if f.endswith(".svg")]
gone = {os.path.realpath(p) for p in F if not os.path.islink(p) and REAL.search(p) and not KEEP.search(p)}
n = 0
for p in F:
    if os.path.realpath(p) in gone: os.unlink(p); n += 1
dead = 0
for t in os.listdir(I):
    if not re.match("WhiteSur|AnodizedOS", t): continue
    for d, _, fs in os.walk(f"{I}/{t}"):
        for f in fs:
            p = os.path.join(d, f)
            if os.path.islink(p) and not os.path.exists(p): os.unlink(p); dead += 1
print(f"Apple shapes: {len(gone)} pictures, {n} names removed, {dead} links to nothing cleaned up")
if "-v" in sys.argv: print(*sorted(os.path.relpath(g, os.path.realpath(I)) for g in gone), sep="\n")
