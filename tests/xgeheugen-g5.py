"""xgeheugen-g5.py: (on the G5) does the X server get back what it drew? Draws a stripe per line in pixmaps of several sizes and reads them back; says per size which line really holds line 0, 1, 2 ..."""
import ctypes as C, ctypes.util as U
X = C.CDLL(U.find_library("X11") or "libX11.so.6"); P = C.c_void_p; UL = C.c_ulong
for f, r, a in (("XOpenDisplay", P, [C.c_char_p]), ("XDefaultRootWindow", UL, [P]), ("XCreatePixmap", UL, [P, UL, C.c_uint, C.c_uint, C.c_uint]), ("XCreateGC", P, [P, UL, UL, P]), ("XSetForeground", C.c_int, [P, P, UL]), ("XFillRectangle", C.c_int, [P, UL, P, C.c_int, C.c_int, C.c_uint, C.c_uint]),
 ("XGetImage", P, [P, UL, C.c_int, C.c_int, C.c_uint, C.c_uint, UL, C.c_int]), ("XGetPixel", UL, [P, C.c_int, C.c_int]), ("XSync", C.c_int, [P, C.c_int]), ("XFreePixmap", C.c_int, [P, UL]), ("XCopyArea", C.c_int, [P, UL, UL, P, C.c_int, C.c_int, C.c_uint, C.c_uint, C.c_int, C.c_int])): g = getattr(X, f); g.restype = r; g.argtypes = a
d = X.XOpenDisplay(None); root = X.XDefaultRootWindow(d)
for w, h in ((16, 16), (64, 64), (100, 100), (128, 256), (300, 200), (562, 640), (1024, 300), (1920, 1200)):
    p = X.XCreatePixmap(d, root, w, h, 24); q = X.XCreatePixmap(d, root, w, h, 24); gc = X.XCreateGC(d, p, 0, None)
    for y in range(h): X.XSetForeground(d, gc, y + 1); X.XFillRectangle(d, p, gc, 0, y, w, 1)
    X.XSync(d, 0); out = []
    for n, s in (("drawn", p), ("copied", q)):
        if s == q: X.XCopyArea(d, p, q, gc, 0, 0, w, h, 0, 0)
        i = X.XGetImage(d, s, 0, 0, w, h, 0xffffffff, 2); got = [X.XGetPixel(i, w // 2, y) & 0xffffff for y in range(h)]; bad = sum(g != y + 1 for y, g in enumerate(got)); out.append(f"{n} {bad} of {h} lines wrong" + (f", first {got[:10]}" if bad else ""))
    print(f"{w}x{h}: " + "; ".join(out)); X.XFreePixmap(d, p); X.XFreePixmap(d, q)
