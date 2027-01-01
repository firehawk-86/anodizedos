"""kaart-vlak.py [/dev/dri/renderD128|software]: does the card draw and count right? Draws small things out of sight, reads the pixels back and compares.
On the G5 with our r600 library: LD_LIBRARY_PATH=~/proef/kaart/gl python3 kaart-vlak.py /dev/dri/renderD128"""
import ctypes as C, os, sys, time, struct
P, I, U, F = C.c_void_p, C.c_int, C.c_uint, C.c_float; N = 64
gbm, egl, gl = C.CDLL("libgbm.so.1"), C.CDLL("libEGL.so.1"), C.CDLL("libGL.so.1")
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
gp = fn(egl, "eglGetProcAddress", P, C.c_char_p)
def g(n, r, *a): return C.CFUNCTYPE(r, *a)(gp(n.encode()))
where = sys.argv[1] if len(sys.argv) > 1 else "/dev/dri/renderD128"
if where == "software": os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"; plat, dev = 0x31DD, None
else: plat, dev = 0x31D7, fn(gbm, "gbm_create_device", P, I)(os.open(where, os.O_RDWR)); assert dev, "gbm"
d = g("eglGetPlatformDisplayEXT", P, U, P, P)(plat, dev, None); a, b = I(), I()
assert fn(egl, "eglInitialize", U, P, P, P)(d, C.byref(a), C.byref(b)), "eglInitialize"
fn(egl, "eglBindAPI", U, U)(0x30A2); ctx = fn(egl, "eglCreateContext", P, P, P, P, P)(d, None, None, None); assert ctx, "context"
assert fn(egl, "eglMakeCurrent", U, P, P, P, P)(d, None, None, ctx)
s = fn(gl, "glGetString", C.c_char_p, U); print(s(0x1F01).decode(), "|", s(0x1F02).decode()); print("library:", *{l.split()[-1] for l in open("/proc/self/maps") if "libgallium" in l}, flush=True)
def shader(k, src):
    o = g("glCreateShader", U, U)(k); p = C.c_char_p(src.encode()); g("glShaderSource", None, U, I, P, P)(o, 1, C.byref(p), None); g("glCompileShader", None, U)(o)
    v = I(); g("glGetShaderiv", None, U, U, P)(o, 0x8B81, C.byref(v)); assert v.value, "shader"; return o
def prog(vs, fs):
    p = g("glCreateProgram", U)(); [g("glAttachShader", None, U, U)(p, shader(k, "#version 120\n" + x)) for k, x in ((0x8B31, vs), (0x8B30, fs))]
    for i, n in enumerate((b"pos", b"col")): g("glBindAttribLocation", None, U, U, C.c_char_p)(p, i, n)
    g("glLinkProgram", None, U)(p); v = I(); g("glGetProgramiv", None, U, U, P)(p, 0x8B82, C.byref(v)); assert v.value, "link"; return p
use, uloc = g("glUseProgram", None, U), g("glGetUniformLocation", I, U, C.c_char_p); err = fn(gl, "glGetError", U)
plain = prog("attribute vec2 pos; void main(){ gl_Position = vec4(pos/32.0-1.0, 0.0, 1.0); }", "uniform vec4 c; void main(){ gl_FragColor = c; }")
vcol = prog("attribute vec2 pos; attribute vec4 col; varying vec4 v; void main(){ v = col; gl_Position = vec4(pos/32.0-1.0, 0.0, 1.0); }", "varying vec4 v; void main(){ gl_FragColor = v; }")
tex = prog("attribute vec2 pos; varying vec2 t; void main(){ t = pos/64.0; gl_Position = vec4(pos/32.0-1.0, 0.0, 1.0); }", "uniform sampler2D s; varying vec2 t; void main(){ gl_FragColor = texture2D(s, t); }")
def texture(ifmt, fmt, typ, data, n=N):
    t = U(); fn(gl, "glGenTextures", None, I, P)(1, C.byref(t)); fn(gl, "glBindTexture", None, U, U)(0x0DE1, t)
    for k in (0x2801, 0x2800): fn(gl, "glTexParameteri", None, U, U, I)(0x0DE1, k, 0x2600)
    fn(gl, "glPixelStorei", None, U, I)(0x0CF5, 1); fn(gl, "glTexImage2D", None, U, I, I, I, I, I, U, U, P)(0x0DE1, 0, ifmt, n, n, 0, fmt, typ, data); return t
fb = U(); g("glGenFramebuffers", None, I, P)(1, C.byref(fb)); bind = g("glBindFramebuffer", None, U, U); bind(0x8D40, fb)
def target(t): g("glFramebufferTexture2D", None, U, U, U, U, I)(0x8D40, 0x8CE0, 0x0DE1, t, 0); assert g("glCheckFramebufferStatus", U, U)(0x8D40) == 0x8CD5, "framebuffer"
view = texture(0x8058, 0x80E1, 0x8367, None); target(view); fn(gl, "glViewport", None, I, I, I, I)(0, 0, N, N)
def clear(*c): fn(gl, "glClearColor", None, F, F, F, F)(*c); fn(gl, "glClear", None, U)(0x4000)
attr, on = g("glVertexAttribPointer", None, U, I, U, C.c_ubyte, I, P), g("glEnableVertexAttribArray", None, U); draw = fn(gl, "glDrawArrays", None, U, I, I); on(0)
def rgba(): b = (C.c_ubyte * (N * N * 4))(); fn(gl, "glReadPixels", None, I, I, I, I, U, U, P)(0, 0, N, N, 0x1908, 0x1401, b); return bytes(b)
def words(): b = (U * (N * N))(); fn(gl, "glReadPixels", None, I, I, I, I, U, U, P)(0, 0, N, N, 0x80E1, 0x8367, b); return list(b)
bad = 0
def check(name, want, tol=1):
    global bad; have = rgba(); w = b"".join(bytes(want(x, y)) for y in range(N) for x in range(N)); wrong = [i // 4 for i in range(0, len(w), 4) if any(abs(p - q) > tol for p, q in zip(w[i:i+4], have[i:i+4]))]
    e = err(); ok = not wrong and not e; bad += not ok; print("%-46s %s" % (name, "good" if ok else "WRONG: %d of %d pixels, first (%d,%d) is %s, want %s, error %#x" % (len(wrong), N * N, *((wrong[0] % N, wrong[0] // N, tuple(have[wrong[0]*4:wrong[0]*4+4]), tuple(w[wrong[0]*4:wrong[0]*4+4])) if wrong else (0, 0, "-", "-")), e)), flush=True)
R, G, B, W0 = (255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (0, 0, 0, 0)
clear(1, 0, 0, 1); check("clear red", lambda x, y: R)
w = words(); ok = all(v == 0xFFFF0000 for v in w); bad += not ok; print("%-46s %s" % ("read back as 32-bit words", "good" if ok else "WRONG: %#010x, want 0xffff0000" % w[0]))
sv = (C.c_short * 8)(0, 0, 32, 0, 32, 64, 0, 64); attr(0, 2, 0x1402, 0, 0, sv); use(plain); g("glUniform4f", None, I, F, F, F, F)(uloc(plain, b"c"), 0, 1, 0, 1); draw(7, 0, 4); check("half green, corners as 16-bit numbers", lambda x, y: G if x < 32 else R)
clear(0, 0, 0, 0); fv = (F * 8)(0, 0, 64, 0, 64, 32, 0, 32); cv = (C.c_ubyte * 16)(*(10, 60, 200, 255) * 4); attr(0, 2, 0x1406, 0, 0, fv); on(1); attr(1, 4, 0x1401, 1, 0, cv); use(vcol); draw(7, 0, 4); check("colour per corner as bytes", lambda x, y: (10, 60, 200, 255) if y < 32 else W0)
ix = (C.c_ushort * 6)(0, 1, 2, 0, 2, 3); clear(0, 0, 0, 0); fn(gl, "glDrawElements", None, U, I, U, P)(4, 6, 0x1403, ix); check("the same with a list of corners", lambda x, y: (10, 60, 200, 255) if y < 32 else W0)
g("glDisableVertexAttribArray", None, U)(1); full = (C.c_short * 8)(0, 0, 64, 0, 64, 64, 0, 64); attr(0, 2, 0x1402, 0, 0, full); use(tex); g("glUniform1i", None, I, I)(uloc(tex, b"s"), 0)
pat = lambda x, y: (x * 4, y * 4, (x ^ y) * 4, 255)
def show(name, t, want, tol=1): fn(gl, "glBindTexture", None, U, U)(0x0DE1, t); clear(0, 0, 0, 0); draw(7, 0, 4); check(name, want, tol)
dat = b"".join(bytes(pat(x, y)) for y in range(N) for x in range(N)); show("picture as bytes", texture(0x8058, 0x1908, 0x1401, dat), pat)
wd = b"".join(struct.pack("=I", 255 << 24 | p[0] << 16 | p[1] << 8 | p[2]) for y in range(N) for x in range(N) for p in (pat(x, y),)); t32 = texture(0x8058, 0x80E1, 0x8367, wd); show("picture as 32-bit words (the desktop's way)", t32, pat)
show("letters: 8-bit picture", texture(0x803C, 0x1906, 0x1401, bytes((x * y) & 255 for y in range(N) for x in range(N))), lambda x, y: (0, 0, 0, (x * y) & 255))
show("16-bit picture (565)", texture(0x8D62, 0x1907, 0x8363, b"".join(struct.pack("=H", (x >> 1) << 11 | y << 5 | (y >> 1)) for y in range(N) for x in range(N))), lambda x, y: ((x >> 1) * 255 // 31, y * 255 // 63, (y >> 1) * 255 // 31, 255), 2)
t2 = texture(0x8058, 0x80E1, 0x8367, None); target(t32); fn(gl, "glCopyTexSubImage2D", None, U, I, I, I, I, I, I, I)(0x0DE1, 0, 0, 0, 0, 0, N, N); target(view); show("copied inside the card", t2, pat)
fn(gl, "glEnable", None, U)(0x0BE2); fn(gl, "glBlendFunc", None, U, U)(1, 0x0303); clear(1, 1, 1, 1); use(plain); g("glUniform4f", None, I, F, F, F, F)(uloc(plain, b"c"), .5, 0, 0, .5); draw(7, 0, 4); check("half see-through red on white", lambda x, y: (255, 127, 127, 255), 2)
t0 = time.time(); n = 0
while time.time() - t0 < 2: [draw(7, 0, 4) for _ in range(200)]; fn(gl, "glFinish", None)(); n += 200
print("%d small squares per second, drawing for 2 s; error %#x" % (n / (time.time() - t0), err())); print("ALL GOOD" if not bad else "%d WRONG" % bad); sys.exit(bad > 0)
