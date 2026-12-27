#!/usr/bin/python3
"""wissel-kijk.py SECONDS COMMAND...: start COMMAND and watch the screen (on the Mac, see wissel-g5.sh): per part of the screen when it first changed, when it was quiet, how often it changed; and what the processors did."""
import ctypes as C, sys, time, zlib, subprocess, os
X = C.CDLL("libX11.so.6"); T = float(sys.argv[1])
class Im(C.Structure): _fields_ = [("w", C.c_int), ("h", C.c_int), ("xo", C.c_int), ("fmt", C.c_int), ("data", C.POINTER(C.c_ubyte)), ("bo", C.c_int), ("bu", C.c_int), ("bb", C.c_int), ("pad", C.c_int), ("depth", C.c_int), ("bpl", C.c_int)]
X.XOpenDisplay.restype = C.c_void_p; X.XDefaultRootWindow.restype = C.c_ulong; X.XGetImage.restype = C.POINTER(Im); d = C.c_void_p(X.XOpenDisplay(None)); r = X.XDefaultRootWindow(d)
def pak(x, y, w): i = X.XGetImage(d, C.c_ulong(r), x, y, w, 1, C.c_ulong(0xffffffff), 2); q = C.string_at(i.contents.data, i.contents.bpl); X.XDestroyImage(i); return q
D = {"bar left": [(0, y, 700) for y in (6, 14, 22)], "bar right": [(1200, y, 660) for y in (6, 14, 22)], "wallpaper": [(20, y, 30) for y in (300, 700, 1000)] + [(960, 800, 500)], "Files frame": [(100, y, 800) for y in (100, 108)], "Files inside": [(100, y, 800) for y in (180, 300, 420, 560)],
     "Mousepad": [(1050, y, 700) for y in (150, 300, 450)], "dock": [(600, y, 720) for y in (1130, 1150, 1175)]}
def cpu():
    o = {}
    for p in os.listdir("/proc"):
        if p.isdigit():
            try: s = open(f"/proc/{p}/stat").read().rsplit(")", 1); o[p] = (sum(map(int, s[1].split()[11:13])), s[0].split("(", 1)[1])
            except OSError: pass
    return o
oud = {n: [pak(*z) for z in v] for n, v in D.items()}; log = {n: [] for n in D}; c0 = cpu(); t0 = time.time(); p = subprocess.Popen(sys.argv[2:]); klaar = None; n = 0
while time.time() - t0 < T:
    if klaar is None and p.poll() is not None: klaar = time.time() - t0
    for k, v in D.items():
        b = [pak(*z) for z in v]
        if b != oud[k]: log[k].append(time.time() - t0); oud[k] = b
    n += 1; time.sleep(.012)
c1 = cpu(); print("command done after %.2f s, %d looks" % (klaar or -1, n)); print("quiet: " + "; ".join("%s %.2f-%.2f (%d)" % (k, v[0], v[-1], len(v)) if v else k + " -" for k, v in log.items())); print("ALL QUIET %.2f s" % max([v[-1] for v in log.values() if v] or [0]))
print("processor s: " + ", ".join("%s %.2f" % (nm, t) for t, nm in sorted((((c1[q][0] - c0.get(q, (0,))[0]) / 100, c1[q][1]) for q in c1), reverse=True)[:12] if t > .05))
