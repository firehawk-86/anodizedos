"""bureausnel-g5.py: (on the G5) what the desktop asks of the video driver all day, in its own memory, nothing on the screen: sending pictures (browser, video), drawing them with 16-bit corners from a buffer like the X server does, many small pieces, letters, reading back.
Compare two drivers: LD_LIBRARY_PATH=FOLDER_WITH_LIBGALLIUM python3 bureausnel-g5.py. Milliseconds of this program's own time and of the clock per picture, best of 5."""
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
sub = fn(gl, "glTexSubImage2D", None, U, I, I, I, I, I, U, U, P); da = fn(gl, "glDrawArrays", None, U, I, I); fin = fn(gl, "glFinish", None); gb = ext("glGenBuffers", None, I, P); bb = ext("glBindBuffer", None, U, U); bd = ext("glBufferData", None, U, C.c_ssize_t, P, U)
mr = ext("glMapBufferRange", P, U, C.c_ssize_t, C.c_ssize_t, U); um = ext("glUnmapBuffer", U, U); vp = ext("glVertexAttribPointer", None, U, I, U, U, I, P); ea = ext("glEnableVertexAttribArray", None, U)
def sh(t, s): h = ext("glCreateShader", U, U)(t); b = C.c_char_p(s.encode()); ext("glShaderSource", None, U, I, P, P)(h, 1, C.byref(b), None); ext("glCompileShader", None, U)(h); return h
pr = ext("glCreateProgram", U)(); [ext("glAttachShader", None, U, U)(pr, sh(t, s)) for t, s in ((0x8B31, "attribute vec4 p; varying vec2 c; void main() { gl_Position = vec4(p.xy / vec2(960., 600.) - 1., 0., 1.); c = p.zw / vec2(1920., 1200.); }"), (0x8B30, "uniform sampler2D s; varying vec2 c; void main() { gl_FragColor = texture2D(s, c); }"))]
ext("glBindAttribLocation", None, U, U, C.c_char_p)(pr, 0, b"p"); ext("glLinkProgram", None, U)(pr); ext("glUseProgram", None, U)(pr); ea(0); vb = U(); gb(1, C.byref(vb)); bb(0x8892, vb); GR = 512 * 1024; bd(0x8892, GR, None, 0x88E0); off(0xBE2); pos = [0]
def quads(q, sz=8):   # as glamor: map a piece of the buffer unsynchronised, write the corners, draw
    b = b"".join(array.array("h", [x, y, u, v, x + w, y, u + w, v, x + w, y + h, u + w, v + h, x, y + h, u, v + h]).tobytes() for x, y, w, h, u, v in q) if isinstance(q, list) else q; n = len(b)
    if pos[0] + n > GR: bd(0x8892, GR, None, 0x88E0); pos[0] = 0
    m = mr(0x8892, pos[0], n, 0x2 | 0x20 | 0x4); C.memmove(m, b, n); um(0x8892); vp(0, 4, 0x1402, 0, 8, P(pos[0])); da(7, 0, n // 8); pos[0] += n
pic = (C.c_ubyte * (1280 * 720 * 4))(*([0x40, 0x80, 0xC0, 0xFF] * 16)); import random; random.seed(1); pak = lambda n, w, h: b"".join(array.array("h", [x, y, u, v, x + w, y, u + w, v, x + w, y + h, u + w, v + h, x, y + h, u, v + h]).tobytes() for x, y, u, v in ((random.randrange(1920 - w), random.randrange(1200 - h), random.randrange(1920 - w), random.randrange(1200 - h)) for _ in range(n)))
vol = pak(1, 1280, 720); klein = pak(400, 40, 24); letters = pak(3000, 9, 16); rb = (C.c_ubyte * (640 * 360 * 4))()
def losse(k):
    for i in range(0, len(k), 32): quads(k[i:i + 32])
# film in a window through the X server (VLC, mpv with xv): three planes of one byte per pixel and a program that makes colours of them; and pictures drawn through a mask, with the target changing every time, as menus and shadows do
at = ext("glActiveTexture", None, U); ul = ext("glGetUniformLocation", I, U, C.c_char_p); u1 = ext("glUniform1i", None, I, I); usep = ext("glUseProgram", None, U); fbt = ext("glFramebufferTexture2D", None, U, U, U, U, I); vsb = "attribute vec4 p; varying vec2 c; void main() { gl_Position = vec4(p.xy / vec2(960., 600.) - 1., 0., 1.); c = p.zw / vec2(1920., 1200.); }"
def prog(fs):
    q = ext("glCreateProgram", U)(); [ext("glAttachShader", None, U, U)(q, sh(t, x)) for t, x in ((0x8B31, vsb), (0x8B30, fs))]; ext("glBindAttribLocation", None, U, U, C.c_char_p)(q, 0, b"p"); ext("glLinkProgram", None, U)(q); usep(q)
    for i, n in enumerate((b"a", b"b", b"d")): u1(ul(q, n), i)
    return q
def vlak(w, h):
    t = U(); gen(1, C.byref(t)); bind(0xDE1, t); [par(0xDE1, k, v) for k, v in ((0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F))]; img(0xDE1, 0, 0x8040, w, h, 0, 0x1909, 0x1401, None); return t
Y, CU, CV = vlak(1280, 720), vlak(640, 360), vlak(640, 360); yuv = prog("uniform sampler2D a, b, d; varying vec2 c; void main() { float y = 1.164 * (texture2D(a, c).r - .0625); float u = texture2D(b, c).r - .5, v = texture2D(d, c).r - .5; gl_FragColor = vec4(y + 1.596 * v, y - .813 * v - .391 * u, y + 2.018 * u, 1.); }"); mask = prog("uniform sampler2D a, b; varying vec2 c; void main() { gl_FragColor = texture2D(a, c) * texture2D(b, c).r; }")
dst2 = tex(0); bind(0xDE1, src); heel = pak(1, 1919, 1199); stuk = pak(1, 300, 200)
def film():
    usep(yuv); fn(gl, "glPixelStorei", None, U, I)(0xCF5, 1)
    for i, (t, w, h) in enumerate(((Y, 1280, 720), (CU, 640, 360), (CV, 640, 360))): at(0x84C0 + i); bind(0xDE1, t); sub(0xDE1, 0, 0, 0, w, h, 0x1909, 0x1401, pic)
    quads(heel); at(0x84C0); bind(0xDE1, src); usep(pr); fn(gl, "glPixelStorei", None, U, I)(0xCF5, 4)
def masker():
    usep(mask); on(0xBE2); at(0x84C1); bind(0xDE1, Y); at(0x84C0); bind(0xDE1, src)
    for i in range(40): fbt(0x8D40, 0x8CE0, 0xDE1, dst2 if i & 1 else dst, 0); quads(stuk)
    fbt(0x8D40, 0x8CE0, 0xDE1, dst, 0); off(0xBE2); usep(pr)
usep(pr)
T = [("send 1280x720", 30, lambda: (sub(0xDE1, 0, 0, 0, 1280, 720, 0x80E1, 0x8367, pic), quads(vol))), ("send 640x360", 60, lambda: (sub(0xDE1, 0, 0, 0, 640, 360, 0x80E1, 0x8367, pic), quads(vol))), ("send 16 of 256x32", 40, lambda: ([sub(0xDE1, 0, 100, 40 * i, 256, 32, 0x80E1, 0x8367, pic) for i in range(16)], quads(vol))), ("copy 400 pieces, one call", 60, lambda: quads(klein)), ("copy 400 pieces, 400 calls", 12, lambda: losse(klein)), ("3000 letters, one call", 40, lambda: quads(letters)), ("film 1280x720, 3 planes", 20, film), ("40 masks, 2 targets", 20, masker), ("read back 640x360", 20, lambda: (quads(vol), rp(0, 0, 640, 360, 0x80E1, 0x8367, rb)))]
for name, n, f in T:
    f(); fin(); r = []; c = []
    for _ in range(5):
        t = time.perf_counter(); k = time.process_time()
        for _ in range(n): f()
        fin(); r.append((time.perf_counter() - t) / n * 1e3); c.append((time.process_time() - k) / n * 1e3)
    print("%-28s clock %7.2f ms   processor %7.2f ms" % (name, min(r), min(c)))
rp(100, 100, 1, 1, 0x1908, 0x1401, buf); print("error", fn(gl, "glGetError", U)())
