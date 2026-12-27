#!/usr/bin/python3
"""wr-kijk.py LOG [FROM-S TO-S] [MIN-AREA]: reads what a browser built with src/wr-kijk.patch writes when started with WR_KIJK=1: which tiles WebRender draws again and why.
Per drawn frame: time since the first line, area drawn again (pixels), number of tiles, reasons, and what differed first."""
import re, sys
L = [l for l in open(sys.argv[1], errors="replace") if l.startswith("KIJK ")]; t0 = int(L[0].split()[1]); a, b = (float(x) for x in (sys.argv[2:4] or (0, 1e9))); mn = int(sys.argv[4]) if len(sys.argv) > 4 else 200000
F = []
for l in L:
    t = (int(l.split()[1]) - t0) / 1000
    if not F or t - F[-1][0] > .012: F.append([t, []])
    F[-1][1].append(l.split(None, 2)[2].strip()); 
box = lambda s: [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]
def dirty(l):
    m = re.search(r"dirty (.*)$", l); v = box(m.group(1)); return max(0, v[2] - v[0]) * max(0, v[3] - v[1]) if len(v) >= 4 else 0
tot = {}
for t, ls in F:
    tiles = [l for l in ls if l.startswith("tile")]; last = {}
    for l in tiles: last[l.split(" dirty")[0].rsplit(" ", 1)[0]] = dirty(l)
    A = sum(last.values()); r = {}
    for l in tiles: k = l.split(" dirty")[0].rsplit(" ", 1)[1]; r[k] = r.get(k, 0) + 1
    if A >= mn: tot["frames"] = tot.get("frames", 0) + 1
    if a <= t <= b and A >= mn:
        print("%7.2f s  %8d px  %2d tiles  %s" % (t, A, len(last), r))
        for l in [l for l in ls if not l.startswith("tile")][:4]: print("            " + l[:420])
print("frames with at least %d px drawn again: %d of %d" % (mn, tot.get("frames", 0), len(F)))
