"""focus.py (inside the running system, DISPLAY set): does a window that carries a user time get the focus? Debian's xfwm4 reads that time wrong on 64-bit big-endian (src/bureau/xfwm4-focus.patch)."""
import ctypes as C, ctypes.util as U, time, os
X = C.CDLL(U.find_library("X11") or "libX11.so.6"); L = C.c_long; P = C.c_void_p
for f, r, a in (("XOpenDisplay", P, [C.c_char_p]), ("XDefaultRootWindow", C.c_ulong, [P]), ("XCreateSimpleWindow", C.c_ulong, [P, C.c_ulong, C.c_int, C.c_int, C.c_uint, C.c_uint, C.c_uint, C.c_ulong, C.c_ulong]), ("XInternAtom", C.c_ulong, [P, C.c_char_p, C.c_int]),
 ("XChangeProperty", C.c_int, [P, C.c_ulong, C.c_ulong, C.c_ulong, C.c_int, C.c_int, P, C.c_int]), ("XMapWindow", C.c_int, [P, C.c_ulong]), ("XSync", C.c_int, [P, C.c_int]), ("XStoreName", C.c_int, [P, C.c_ulong, C.c_char_p]), ("XDestroyWindow", C.c_int, [P, C.c_ulong]),
 ("XGetWindowProperty", C.c_int, [P, C.c_ulong, C.c_ulong, L, L, C.c_int, C.c_ulong, P, P, P, P, C.POINTER(C.POINTER(C.c_ulong))])): g = getattr(X, f); g.restype = r; g.argtypes = a
d = X.XOpenDisplay(None)
if not d: print("focus: no screen to test on (log in first)"); raise SystemExit
root = X.XDefaultRootWindow(d); at = lambda n: X.XInternAtom(d, n, 0)
def active():
    t, n, r = C.c_ulong(), C.c_ulong(), C.c_ulong(); f = C.c_int(); p = C.POINTER(C.c_ulong)(); X.XGetWindowProperty(d, root, at(b"_NET_ACTIVE_WINDOW"), 0, 1, 0, 33, C.byref(t), C.byref(f), C.byref(n), C.byref(r), C.byref(p)); return p[0] if n.value else 0
def proef(tijd):
    w = X.XCreateSimpleWindow(d, root, 200, 200, 320, 200, 0, 0, 0xffffff); X.XStoreName(d, w, b"focus test"); v = C.c_ulong(tijd); X.XChangeProperty(d, w, at(b"_NET_WM_USER_TIME"), 6, 32, 0, C.byref(v), 1); X.XMapWindow(d, w); X.XSync(d, 0)
    for i in range(20):
        time.sleep(.2)
        if active() == w: break
    r = active() == w; X.XDestroyWindow(d, w); X.XSync(d, 0); time.sleep(.5); return r
now = int(float(open("/proc/uptime").read().split()[0]) * 1000); a, b = proef(now), proef(0)
print(("good" if a and not b else "FAIL") + f" focus: window with a time {'gets' if a else 'does NOT get'} it, window with time 0 {'gets it too' if b else 'does not'}")
