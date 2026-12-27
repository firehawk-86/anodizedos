"""hoekproef-g5.py [soft]: does the card read every kind of vertex (bytes, shorts, half floats) rightly? Draws cells off screen and compares the colours. LD_LIBRARY_PATH chooses the Mesa to test."""
import ctypes as C, os
P = C.c_void_p; I = C.c_int; U = C.c_uint
gbm = C.CDLL("libgbm.so.1"); egl = C.CDLL("libEGL.so.1"); gl = C.CDLL("libGL.so.1")
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
import sys
SOFT = "soft" in sys.argv   # without a graphics card: Mesa's own drawing (softpipe), for the emulator
gp = fn(egl, "eglGetProcAddress", P, C.c_char_p); ext = lambda n, r, *a: C.CFUNCTYPE(r, *a)(gp(n.encode()))
if SOFT: os.environ.update(LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="softpipe"); C.CDLL(None).setenv(b"LIBGL_ALWAYS_SOFTWARE", b"1", 1); C.CDLL(None).setenv(b"GALLIUM_DRIVER", b"softpipe", 1)
else: fd = os.open("/dev/dri/renderD128", os.O_RDWR); dev = fn(gbm, "gbm_create_device", P, I)(fd)
dpy = ext("eglGetPlatformDisplayEXT", P, U, P, P)(0x31DD if SOFT else 0x31D7, None if SOFT else dev, None); a, b = I(), I(); assert fn(egl, "eglInitialize", U, P, P, P)(dpy, C.byref(a), C.byref(b)), "eglInitialize"
fn(egl, "eglBindAPI", U, U)(0x30A2); ctx = fn(egl, "eglCreateContext", P, P, P, P, P)(dpy, None, None, None); assert ctx, "context"; assert fn(egl, "eglMakeCurrent", U, P, P, P, P)(dpy, None, None, ctx)
print(fn(gl, "glGetString", C.c_char_p, U)(0x1F01).decode(), [l.split("/")[-1] + (" (light)" if "anodizedos" in l else " (Debian)") for l in {x.split()[-1] for x in open("/proc/self/maps") if "libgallium" in x}])
img = ext("eglCreateImageKHR", P, P, P, U, P, P); tex2 = ext("glEGLImageTargetTexture2DOES", None, U, P); gen = fn(gl, "glGenTextures", None, I, P); bind = fn(gl, "glBindTexture", None, U, U); par = fn(gl, "glGetTexLevelParameteriv", None, U, I, U, P)
F = C.c_float; g = lambda n, r, *a: ext(n, r, *a); import random, struct
random.seed(7); N = 8
def shader(k, src):
    o = g("glCreateShader", U, U)(k); p = C.c_char_p(src.encode()); g("glShaderSource", None, U, I, P, P)(o, 1, C.byref(p), None); g("glCompileShader", None, U)(o); v = I(); g("glGetShaderiv", None, U, U, P)(o, 0x8B81, C.byref(v)); assert v.value, src; return o
p = g("glCreateProgram", U)()
for k, x in ((0x8B31, "#version 120\nattribute vec2 pos; attribute vec4 val; uniform vec2 m; varying vec4 c;\nvoid main(){ gl_Position = vec4(pos, 0.0, 1.0); c = val * m.x + m.y; }"), (0x8B30, "#version 120\nvarying vec4 c; void main(){ gl_FragColor = c; }")): g("glAttachShader", None, U, U)(p, shader(k, x))
g("glBindAttribLocation", None, U, U, C.c_char_p)(p, 0, b"pos"); g("glBindAttribLocation", None, U, U, C.c_char_p)(p, 1, b"val"); g("glLinkProgram", None, U)(p); g("glUseProgram", None, U)(p); um = g("glGetUniformLocation", I, U, C.c_char_p)(p, b"m")
t = U(); gen(1, C.byref(t)); bind(0x0DE1, t); fn(gl, "glTexImage2D", None, U, I, I, I, I, I, U, U, P)(0x0DE1, 0, 0x8058, 8 * N, 8, 0, 0x80E1, 0x1401, None); fn(gl, "glTexParameteri", None, U, U, I)(0x0DE1, 0x2801, 0x2600)
fb = U(); g("glGenFramebuffers", None, I, P)(1, C.byref(fb)); g("glBindFramebuffer", None, U, U)(0x8D40, fb); g("glFramebufferTexture2D", None, U, U, U, U, I)(0x8D40, 0x8CE0, 0x0DE1, t, 0); fn(gl, "glViewport", None, I, I, I, I)(0, 0, 8 * N, 8)
vb = U(); g("glGenBuffers", None, I, P)(1, C.byref(vb)); g("glBindBuffer", None, U, U)(0x8892, vb); g("glEnableVertexAttribArray", None, U)(0); g("glEnableVertexAttribArray", None, U)(1)
#       name            GL type  letter, lowest, highest, divide by when normalized
K = {"ubyte": (0x1401, "B", 0, 255, 255.), "byte": (0x1400, "b", -127, 127, 127.), "ushort": (0x1403, "H", 0, 65535, 65535.), "short": (0x1402, "h", -32767, 32767, 32767.), "half": (0x140B, "e", 0, 1, 1.), "float": (0x1406, "f", 0, 1, 1.)}
bad = tests = 0
for name, (ty, let, lo, hi, div) in K.items():
    for cnt in (1, 2, 3, 4, "bgra"):
        for norm in ((1, 0) if name not in ("half", "float") else (0,)):
            for shift in ((0, 2) if name == "ushort" and cnt == 2 else (0,)):   # shift: not on a multiple of four, the CPU has to help
                if cnt == "bgra" and (name != "ubyte" or not norm): continue
                n = 4 if cnt == "bgra" else cnt; A = [[random.uniform(0, 1) if let in "ef" else random.randint(lo, hi) for _ in range(n)] for _ in range(N)]; raw = b""; sz = (struct.calcsize(let) * n + shift + 3) // 4 * 4
                for i, a in enumerate(A):
                    x0, x1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N; e = (b"\0" * shift + struct.pack("=%d%s" % (n, let), *a)).ljust(sz, b"\0")
                    for x, y in ((x0, -1), (x1, -1), (x1, 1), (x0, -1), (x1, 1), (x0, 1)): raw += struct.pack("=2f", x, y) + e
                m = 1. if norm or let in "ef" else 1 / div; sc, ad = (m / 2, .5) if lo < 0 else (m, 0.); g("glUniform2f", None, I, F, F)(um, sc, ad); g("glBufferData", None, U, C.c_ssize_t, P, U)(0x8892, len(raw), raw, 0x88E4)
                va = g("glVertexAttribPointer", None, U, I, U, C.c_ubyte, I, P); va(0, 2, 0x1406, 0, 8 + sz, None); va(1, 0x80E1 if cnt == "bgra" else n, ty, norm, 8 + sz, 8 + shift); fn(gl, "glClear", None, U)(0x4000); fn(gl, "glDrawArrays", None, U, I, I)(4, 0, 6 * N)
                o = (C.c_ubyte * (8 * N * 8 * 4))(); fn(gl, "glReadPixels", None, I, I, I, I, U, U, P)(0, 0, 8 * N, 8, 0x1908, 0x1401, o); w = 0
                for i, a in enumerate(A):
                    v = [x / div if norm else float(x) for x in a]; v = [v[2], v[1], v[0], v[3]] if cnt == "bgra" else v + [0., 0., 0., 1.][n:]; want = [max(0, min(1, x * sc + ad)) * 255 for x in v]; got = list(o[(4 * 8 * N + 8 * i + 4) * 4:][:4]); w += any(abs(x - y) > 2.1 for x, y in zip(want, got)); one = (want, got)
                tests += 1; bad += w > 0
                if w: print(f"WRONG {name} x{cnt} {'normalized' if norm else 'plain'} shift {shift}: {w} of {N} cells; last wanted {[round(x) for x in one[0]]} got {one[1]}")
print(f"vertices: {tests - bad} of {tests} kinds right, GL error {fn(gl, 'glGetError', U)()}")
