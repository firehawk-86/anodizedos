"""glamorproef-g5.py: (on the G5) draw one line per row the way the X server (glamor) does and read it back. LD_LIBRARY_PATH chooses the Mesa to test; nothing is drawn on the screen."""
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

S, F = C.c_short, C.c_float
g = lambda n, r, *a: ext(n, r, *a)
def shader(k, src):
    o = g("glCreateShader", U, U)(k); p = C.c_char_p(src.encode()); g("glShaderSource", None, U, I, P, P)(o, 1, C.byref(p), None); g("glCompileShader", None, U)(o); v = I(); g("glGetShaderiv", None, U, U, P)(o, 0x8B81, C.byref(v)); assert v.value, "shader"; return o
def prog(pos):
    p = g("glCreateProgram", U)(); [g("glAttachShader", None, U, U)(p, shader(k, x)) for k, x in ((0x8B31, "#version 120\nattribute vec2 primitive; uniform vec4 v_matrix;\nvoid main(){ " + pos + " }"), (0x8B30, "#version 120\nuniform vec4 fg; void main(){ gl_FragColor = fg; }"))]
    g("glBindAttribLocation", None, U, U, C.c_char_p)(p, 0, b"primitive"); g("glLinkProgram", None, U)(p); return p
PR = {"xz/yw as in glamor": "gl_Position.xy = primitive.xy * v_matrix.xz + v_matrix.yw; gl_Position.zw = vec2(0.0, 1.0);", "x and y apart": "gl_Position = vec4(primitive.x * v_matrix.x + v_matrix.y, primitive.y * v_matrix.z + v_matrix.w, 0.0, 1.0);", "numbers in the shader": "gl_Position = vec4(primitive.x * %f - 1.0, primitive.y * %f - 1.0, 0.0, 1.0);"}
T = {"short": (S, 0x1402, 4), "float": (F, 0x1406, 8)}
def scale(got, h):
    """which line number stands on the last and the middle row: 1.00 = right"""
    ok = [(y, a) for y, a in enumerate(got) if a >= 0]; return "last filled row %d, line there %d" % ok[-1] if ok else "nothing drawn"
p = prog("gl_Position = vec4(primitive.x * v_matrix.x + v_matrix.y, primitive.y * v_matrix.z + v_matrix.w, 0.0, 1.0);"); g("glUseProgram", None, U)(p); L = lambda x: g("glGetUniformLocation", I, U, C.c_char_p)(p, x)
for w, h in ((64, 64), (64, 100), (64, 127), (64, 128), (64, 129), (64, 150), (64, 200), (64, 255), (64, 256), (64, 300), (64, 512), (64, 640), (64, 1200), (200, 64), (640, 64)):
    t = U(); gen(1, C.byref(t)); bind(0x0DE1, t); fn(gl, "glTexImage2D", None, U, I, I, I, I, I, U, U, P)(0x0DE1, 0, 0x8058, w, h, 0, 0x80E1, 0x1401, None); fn(gl, "glTexParameteri", None, U, U, I)(0x0DE1, 0x2801, 0x2600)
    fb = U(); g("glGenFramebuffers", None, I, P)(1, C.byref(fb)); g("glBindFramebuffer", None, U, U)(0x8D40, fb); g("glFramebufferTexture2D", None, U, U, U, U, I)(0x8D40, 0x8CE0, 0x0DE1, t, 0); fn(gl, "glViewport", None, I, I, I, I)(0, 0, w, h)
    line = []
    for n, (ct, ty, st) in T.items():
        fn(gl, "glClearColor", None, F, F, F, F)(0, 0, 1, 1); fn(gl, "glClear", None, U)(0x4000); g("glUniform4f", None, I, F, F, F, F)(L(b"v_matrix"), 2 / w, -1, 2 / h, -1); g("glEnableVertexAttribArray", None, U)(0)
        for y in range(h):
            v = (ct * 8)(0, y, w, y, w, y + 1, 0, y + 1); g("glVertexAttribPointer", None, U, I, U, C.c_ubyte, I, P)(0, 2, ty, 0, st, v); g("glUniform4f", None, I, F, F, F, F)(L(b"fg"), (y & 255) / 255, (y >> 8) / 255, 0, 1); fn(gl, "glDrawArrays", None, U, I, I)(7, 0, 4)
        o = (C.c_ubyte * (w * h * 4))(); fn(gl, "glReadPixels", None, I, I, I, I, U, U, P)(0, 0, w, h, 0x1908, 0x1401, o)
        at = lambda x, y: o[(y * w + x) * 4] + 256 * o[(y * w + x) * 4 + 1] if o[(y * w + x) * 4 + 2] == 0 else -1
        got = [at(1, y) for y in range(h)]; line.append(f"{n}: {sum(a != y for y, a in enumerate(got))} wrong, {scale(got, h)}, filled columns {sum(at(x, 0) >= 0 for x in range(w))}")
    print(f"{w}x{h} " + " | ".join(line))
