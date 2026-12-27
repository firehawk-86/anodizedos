"""vulsnel-g5.py: (on the G5, as root or a user of the render group) how fast does the card fill? Draws into its own memory, nothing on the screen, no desktop needed. Follows the clocks of the card: same number = same clocks.
Three numbers: plain fill, blending (memory), a texture drawn blended (as the desktop does). In million pixels per second, best and middle of 5."""
import ctypes as C, os, time, array
P = C.c_void_p; I = C.c_int; U = C.c_uint; F = C.c_float
gbm = C.CDLL("libgbm.so.1"); egl = C.CDLL("libEGL.so.1"); gl = C.CDLL("libGL.so.1")
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
fd = os.open("/dev/dri/renderD128", os.O_RDWR); dev = fn(gbm, "gbm_create_device", P, I)(fd)
gp = fn(egl, "eglGetProcAddress", P, C.c_char_p); ext = lambda n, r, *a: C.CFUNCTYPE(r, *a)(gp(n.encode()))
dpy = ext("eglGetPlatformDisplayEXT", P, U, P, P)(0x31D7, dev, None); a, b = I(), I(); assert fn(egl, "eglInitialize", U, P, P, P)(dpy, C.byref(a), C.byref(b)), "eglInitialize"
fn(egl, "eglBindAPI", U, U)(0x30A2); ctx = fn(egl, "eglCreateContext", P, P, P, P, P)(dpy, None, None, None); assert ctx, "context"; assert fn(egl, "eglMakeCurrent", U, P, P, P, P)(dpy, None, None, ctx)
print(fn(gl, "glGetString", C.c_char_p, U)(0x1F01).decode()); W, H = 1920, 1200
gen = fn(gl, "glGenTextures", None, I, P); bind = fn(gl, "glBindTexture", None, U, U); par = fn(gl, "glTexParameteri", None, U, U, I); img = fn(gl, "glTexImage2D", None, U, I, I, I, I, I, U, U, P)
def tex(fill):
    t = U(); gen(1, C.byref(t)); bind(0xDE1, t)
    for k, v in ((0x2801, 0x2600), (0x2800, 0x2600), (0x2802, 0x812F), (0x2803, 0x812F)): par(0xDE1, k, v)
    img(0xDE1, 0, 0x8058, W, H, 0, 0x80E1, 0x1401, (b"\x40\x80\xc0\x80" * (W * H)) if fill else None); return t
src, dst = tex(1), tex(0); f = U(); ext("glGenFramebuffers", None, I, P)(1, C.byref(f)); ext("glBindFramebuffer", None, U, U)(0x8D40, f); ext("glFramebufferTexture2D", None, U, U, U, U, I)(0x8D40, 0x8CE0, 0xDE1, dst, 0)
assert ext("glCheckFramebufferStatus", U, U)(0x8D40) == 0x8CD5, "framebuffer"; bind(0xDE1, src)
fn(gl, "glViewport", None, I, I, I, I)(0, 0, W, H); on = fn(gl, "glEnable", None, U); off = fn(gl, "glDisable", None, U); fn(gl, "glBlendFunc", None, U, U)(1, 0x303); fn(gl, "glColor4f", None, F, F, F, F)(.2, .3, .4, .5)
beg = fn(gl, "glBegin", None, U); end = fn(gl, "glEnd", None); ver = fn(gl, "glVertex2f", None, F, F); tc = fn(gl, "glTexCoord2f", None, F, F); rp = fn(gl, "glReadPixels", None, I, I, I, I, U, U, P); buf = (C.c_ubyte * 4)()
def draw(n):
    for _ in range(n):
        beg(7)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): tc((x + 1) / 2, (y + 1) / 2); ver(x, y)
        end()
    rp(0, 0, 1, 1, 0x1908, 0x1401, buf)   # waits until the card is ready
for name, bl, tx in (("fill", 0, 0), ("blend", 1, 0), ("texture+blend", 1, 1)):
    (on if bl else off)(0xBE2); (on if tx else off)(0xDE1); draw(20); r = []
    for _ in range(5): t = time.perf_counter(); draw(150); r.append(W * H * 150 / (time.perf_counter() - t) / 1e6)
    r.sort(); print("%-14s best %6.0f  middle %6.0f" % (name, r[-1], r[2]))
