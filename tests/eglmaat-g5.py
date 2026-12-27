"""eglmaat-g5.py: (on the G5) hand a picture buffer over to Mesa the way the X server does (GBM -> EGL image -> texture) and ask how big it is. LD_LIBRARY_PATH chooses the Mesa to test; nothing is drawn on the screen."""
import ctypes as C, os
P = C.c_void_p; I = C.c_int; U = C.c_uint
gbm = C.CDLL("libgbm.so.1"); egl = C.CDLL("libEGL.so.1"); gl = C.CDLL("libGL.so.1")
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
fd = os.open("/dev/dri/renderD128", os.O_RDWR); dev = fn(gbm, "gbm_create_device", P, I)(fd)
gp = fn(egl, "eglGetProcAddress", P, C.c_char_p); ext = lambda n, r, *a: C.CFUNCTYPE(r, *a)(gp(n.encode()))
dpy = ext("eglGetPlatformDisplayEXT", P, U, P, P)(0x31D7, dev, None); a, b = I(), I(); assert fn(egl, "eglInitialize", U, P, P, P)(dpy, C.byref(a), C.byref(b)), "eglInitialize"
fn(egl, "eglBindAPI", U, U)(0x30A2); ctx = fn(egl, "eglCreateContext", P, P, P, P, P)(dpy, None, None, None); assert ctx, "context"; assert fn(egl, "eglMakeCurrent", U, P, P, P, P)(dpy, None, None, ctx)
print(fn(gl, "glGetString", C.c_char_p, U)(0x1F01).decode(), [l.split("/")[-1] + (" (light)" if "anodizedos" in l else " (Debian)") for l in {x.split()[-1] for x in open("/proc/self/maps") if "libgallium" in x}])
mk = fn(gbm, "gbm_bo_create", P, P, U, U, U, U); hnd = fn(gbm, "gbm_bo_get_fd", I, P); strd = fn(gbm, "gbm_bo_get_stride", U, P); imp = fn(gbm, "gbm_bo_import", P, P, U, P, U)
img = ext("eglCreateImageKHR", P, P, P, U, P, P); tex2 = ext("glEGLImageTargetTexture2DOES", None, U, P); gen = fn(gl, "glGenTextures", None, I, P); bind = fn(gl, "glBindTexture", None, U, U); par = fn(gl, "glGetTexLevelParameteriv", None, U, I, U, P)
class D(C.Structure): _fields_ = [("fd", I), ("w", C.c_uint32), ("h", C.c_uint32), ("stride", C.c_uint32), ("fmt", C.c_uint32)]
def size(bo, e=0x30B0, attr=None):
    i = img(dpy, None if attr else None, e, bo, attr); t = U(); gen(1, C.byref(t)); bind(0x0DE1, t)
    if not i: return "no image %x" % fn(egl, "eglGetError", I)()
    tex2(0x0DE1, i); w, h = I(), I(); par(0x0DE1, 0, 0x1000, C.byref(w)); par(0x0DE1, 0, 0x1001, C.byref(h)); return "%dx%d" % (w.value, h.value)
for w, h in ((64, 64), (300, 200), (562, 640), (1920, 1200)):
    bo = mk(dev, w, h, 0x34325258, 4); f = hnd(bo); s = strd(bo); d = D(f, w, h, s, 0x34325258); b2 = imp(dev, 0x5503, C.byref(d), 4)
    at = (I * 13)(0x3057, w, 0x3056, h, 0x3271, 0x34325258, 0x3272, f, 0x3273, 0, 0x3274, s, 0x3038)
    print(f"{w}x{h}: made {size(bo)}, taken over {size(b2) if b2 else 'refused'}, dma-buf {size(None, 0x3270, at)}")
