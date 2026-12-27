#!/usr/bin/python3
"""knipper.py [SECONDS]: does the bar over the film flicker? (on the Mac, in the session) Move the pointer meanwhile (xdotool). Looks at the narrow strip of the bar only, some tens of times a second, and keeps no pictures: brightness, how many different pictures, place and shape of the pointer."""
import ctypes as C, sys, time, zlib, collections
X = C.CDLL("libX11.so.6"); F = C.CDLL("libXfixes.so.3"); T = float(sys.argv[1]) if len(sys.argv) > 1 else 25
class Im(C.Structure): _fields_ = [("w", C.c_int), ("h", C.c_int), ("xo", C.c_int), ("fmt", C.c_int), ("data", C.POINTER(C.c_ubyte)), ("bo", C.c_int), ("bu", C.c_int), ("bb", C.c_int), ("pad", C.c_int), ("depth", C.c_int), ("bpl", C.c_int)]
class Cu(C.Structure): _fields_ = [("x", C.c_short), ("y", C.c_short), ("w", C.c_ushort), ("h", C.c_ushort), ("xh", C.c_ushort), ("yh", C.c_ushort), ("serial", C.c_ulong)]
X.XOpenDisplay.restype = C.c_void_p; X.XDefaultRootWindow.restype = C.c_ulong; X.XGetImage.restype = C.POINTER(Im); F.XFixesGetCursorImage.restype = C.POINTER(Cu)
d = C.c_void_p(X.XOpenDisplay(None)); r = X.XDefaultRootWindow(d); W, H = X.XDisplayWidth(d, 0), X.XDisplayHeight(d, 0); a, b = C.c_int(), C.c_int(); F.XFixesQueryExtension(d, C.byref(a), C.byref(b))
rows = []; t0 = time.time(); w = 700; x = W - w
while time.time() - t0 < T:
    c = F.XFixesGetCursorImage(d).contents; p = (c.x, c.y, c.w, c.h, c.serial)
    i = X.XGetImage(d, C.c_ulong(r), x, H - 32, w, 32, C.c_ulong(0xffffffff), 2); m = i.contents; q = C.string_at(m.data, m.bpl * 32); X.XDestroyImage(i)
    g = q[1::4]; rows.append((time.time() - t0, sum(g) / len(g), zlib.crc32(q), *p))
s = sorted(v[1] for v in rows); med = s[len(s) // 2]; print("looks", len(rows), "per second %.0f" % (len(rows) / (rows[-1][0] - rows[0][0] + .001)), "brightness median %.1f lowest %.1f highest %.1f" % (med, s[0], s[-1]))
o = [v for v in rows if abs(v[1] - med) > .12 * med]; print("far from normal:", len(o), "; ".join("%.2f s %.0f" % (v[0], v[1]) for v in o[:14]))
print("different pictures", len({v[2] for v in rows}), "changes", sum(rows[i][2] != rows[i - 1][2] for i in range(1, len(rows)))); print("pointer shapes", collections.Counter((v[5], v[6], v[7]) for v in rows).most_common(6), "changes", sum(rows[i][7] != rows[i - 1][7] for i in range(1, len(rows))), "moves", sum(rows[i][3:5] != rows[i - 1][3:5] for i in range(1, len(rows))))
