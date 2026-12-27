#!/usr/bin/python3
"""schermklok.py SECONDS [NAME] [MIN-WIDTH]: (on the G5) how regularly do new pictures of a film really reach the screen? Listens with XDamage to what is drawn in the window whose title holds NAME
(default: Anode) and says per 3 s: pictures per second, the usual gap and how many gaps were much longer (= a jerk one can see). Independent of what the browser or YouTube counts."""
import ctypes as C, ctypes.util as U, sys, time, select
X = C.CDLL("libX11.so.6"); D = C.CDLL("libXdamage.so.1"); P, UL, I = C.c_void_p, C.c_ulong, C.c_int
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
secs = float(sys.argv[1]); name = sys.argv[2] if len(sys.argv) > 2 else "Anode"; mw = int(sys.argv[3]) if len(sys.argv) > 3 else 400
d = fn(X, "XOpenDisplay", P, C.c_char_p)(None); root = fn(X, "XDefaultRootWindow", UL, P)(d)
atom = fn(X, "XInternAtom", UL, P, C.c_char_p, I); prop = fn(X, "XGetWindowProperty", I, P, UL, UL, C.c_long, C.c_long, I, UL, P, P, P, P, P); free = fn(X, "XFree", I, P)
def get(w, a, n=1024):
    t, f, c, b, p = UL(), I(), UL(), UL(), P()
    if prop(d, w, atom(d, a, 0), 0, n, 0, 0, C.byref(t), C.byref(f), C.byref(c), C.byref(b), C.byref(p)) or not p.value: return None
    r = (C.cast(p, C.POINTER(UL))[:c.value] if f.value == 32 else C.string_at(p, c.value)); free(p); return r
win = [w for w in get(root, b"_NET_CLIENT_LIST") or [] if name.encode() in (get(w, b"_NET_WM_NAME") or b"")]
if not win: sys.exit("no window with '%s' in the title" % name)
class R(C.Structure): _fields_ = [("x", C.c_short), ("y", C.c_short), ("w", C.c_ushort), ("h", C.c_ushort)]
class E(C.Structure): _fields_ = [("type", I), ("serial", UL), ("send", I), ("d", P), ("drawable", UL), ("damage", UL), ("level", I), ("more", I), ("ts", UL), ("area", R), ("geo", R)]
class Ev(C.Union): _fields_ = [("e", E), ("pad", C.c_long * 24)]
eb, er = I(), I(); fn(D, "XDamageQueryExtension", I, P, P, P)(d, C.byref(eb), C.byref(er)); a, b = I(1), I(1); fn(D, "XDamageQueryVersion", I, P, P, P)(d, C.byref(a), C.byref(b))
fn(D, "XDamageCreate", UL, P, UL, I)(d, win[-1], 0); fn(X, "XFlush", I, P)(d); fd = fn(X, "XConnectionNumber", I, P)(d); pend = fn(X, "XPending", I, P); nxt = fn(X, "XNextEvent", I, P, P)
t0 = time.monotonic(); T = []; big = {}; al = []
while (now := time.monotonic()) - t0 < secs:
    if not pend(d): select.select([fd], [], [], .2); continue
    e = Ev(); nxt(d, C.byref(e)); now = time.monotonic()
    if e.e.type == eb.value and e.e.area.w >= mw:
        k = (e.e.area.w, e.e.area.h); big[k] = big.get(k, 0) + 1; al.append((now, k))
        if not T or now - T[-1] > .006: T.append(now)   # one picture may come in several pieces
g = [(y - x) * 1000 for x, y in zip(T, T[1:])]
if len(g) < 10: sys.exit("hardly anything drawn: %d pictures" % len(T))
m = sorted(g)[len(g) // 2]; print("usual gap %.0f ms (%.0f pictures/s); drawn sizes: %s" % (m, 1000 / m, ", ".join("%dx%d %d times" % (*k, n) for k, n in sorted(big.items(), key=lambda z: -z[1])[:4])))
for s in range(0, int(secs), 3):
    q = [v for v, t in zip(g, T[1:]) if s <= t - t0 < s + 3]
    if q: print("%3d s: %4.1f pictures/s, %2d gaps over 1.6x, longest %3.0f ms" % (s, len(q) / 3, sum(v > 1.6 * m for v in q), max(q)))
if len(sys.argv) > 4:   # fourth argument WIDTH: when was something wider than WIDTH drawn (the whole window instead of only the film), and how long had the film stood still
    print("wide draws:", " ".join("%.2f/%dx%d/%.0f" % (t - t0, *k, 1000 * (t - max([x for x in T if x < t - .006] or [t]))) for t, k in al if k[0] > int(sys.argv[4])))
print("TOTAL %.1f pictures/s, %.1f%% of the gaps over 1.6x, %.1f jerks per second, longest %.0f ms" % (len(g) / (T[-1] - T[0]), 100 * sum(v > 1.6 * m for v in g) / len(g), sum(v > 1.6 * m for v in g) / (T[-1] - T[0]), max(g)))
