"""texturen-g5.py ZIP MB: (on the G5, over ssh, nothing on the screen) load real compressed textures (.dds files of a game, in ZIP) until MB megabytes are in use, and look whether every one still has the colours it had alone. ZIP: make it from the free Doom 3 demo with texturen-zip.py.
Found the fault of 2026-12-28: a piece of the card's memory went on swapping bytes after the boot screen had left it (src/kernel-omdraaien.patch)."""
import ctypes as C, os, random, struct, sys
P = C.c_void_p; I = C.c_int; U = C.c_uint; F = C.c_float
gbm = C.CDLL("libgbm.so.1"); egl = C.CDLL("libEGL.so.1"); gl = C.CDLL("libGL.so.1")
def fn(l, n, r, *a): f = getattr(l, n); f.restype = r; f.argtypes = a; return f
fd = os.open("/dev/dri/renderD128", os.O_RDWR); dev = fn(gbm, "gbm_create_device", P, I)(fd)
gp = fn(egl, "eglGetProcAddress", P, C.c_char_p); ext = lambda n, r, *a: C.CFUNCTYPE(r, *a)(gp(n.encode()))
dpy = ext("eglGetPlatformDisplayEXT", P, U, P, P)(0x31D7, dev, None); a, b = I(), I(); assert fn(egl, "eglInitialize", U, P, P, P)(dpy, C.byref(a), C.byref(b)), "eglInitialize"
fn(egl, "eglBindAPI", U, U)(0x30A2); ctx = fn(egl, "eglCreateContext", P, P, P, P, P)(dpy, None, None, None); assert ctx, "context"; assert fn(egl, "eglMakeCurrent", U, P, P, P, P)(dpy, None, None, ctx)
print(fn(gl, "glGetString", C.c_char_p, U)(0x1F01).decode())
gen = fn(gl, "glGenTextures", None, I, P); bind = fn(gl, "glBindTexture", None, U, U); par = fn(gl, "glTexParameteri", None, U, U, I); img = fn(gl, "glTexImage2D", None, U, I, I, I, I, I, U, U, P)
cimg = ext("glCompressedTexImage2D", None, U, I, U, I, I, I, I, P); err = fn(gl, "glGetError", U); rp = fn(gl, "glReadPixels", None, I, I, I, I, U, U, P); lvl = fn(gl, "glGetTexLevelParameteriv", None, U, I, U, P); gci = ext("glGetCompressedTexImage", None, U, I, P)
beg = fn(gl, "glBegin", None, U); end = fn(gl, "glEnd", None); ver = fn(gl, "glVertex2f", None, F, F); tc = fn(gl, "glTexCoord2f", None, F, F)

import zipfile, hashlib, collections, time
W = 1024; t = (U * 1)(); gen(1, t); bind(0xDE1, t[0]); img(0xDE1, 0, 0x8058, W, W, 0, 0x1908, 0x1401, None); fb = (U * 1)(); ext("glGenFramebuffers", None, I, P)(1, fb); ext("glBindFramebuffer", None, U, U)(0x8D40, fb[0]); ext("glFramebufferTexture2D", None, U, U, U, U, I)(0x8D40, 0x8CE0, 0xDE1, t[0], 0)
fn(gl, "glEnable", None, U)(0xDE1); fn(gl, "glColor4f", None, F, F, F, F)(1, 1, 1, 1); vp = fn(gl, "glViewport", None, I, I, I, I); z = zipfile.ZipFile(sys.argv[1])

DOEL = int(sys.argv[2]) << 20; dele = fn(gl, "glDeleteTextures", None, I, P); F4 = {b"DXT1": 0x83F1, b"DXT3": 0x83F2, b"DXT5": 0x83F3, b"RXGB": 0x83F3}
def laad(d):
    w, h = struct.unpack("<II", d[16:20] + d[12:16]); f4 = d[84:88]; m = struct.unpack("<I", d[28:32])[0]; g = 8 if f4 == b"DXT1" else 16; t = (U * 1)(); gen(1, t); bind(0xDE1, t[0]); p = 128; u, v = w, h; som = 0
    for l in range(m): k = max(1, (u + 3) // 4) * max(1, (v + 3) // 4) * g; cimg(0xDE1, l, F4[f4], u, v, 0, k, d[p:p + k]); p += k; som += k; u = max(1, u // 2); v = max(1, v // 2)
    par(0xDE1, 0x2801, 0x2700); par(0xDE1, 0x2800, 0x2600); return t[0], w, h, som
def zie(t, w, h):
    bind(0xDE1, t); w = min(w, 256); h = min(h, 256); vp(0, 0, w, h); beg(7)   # drawn at 256x256 at most: the level that fits
    for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)): tc(x, y); ver(2 * x - 1, 2 * y - 1)
    end(); buf = (C.c_ubyte * (w * h * 4))(); rp(0, 0, w, h, 0x1908, 0x1401, buf); return hashlib.md5(buf).hexdigest()
D = {n: z.read(n) for n in z.namelist()}; D = {n: d for n, d in D.items() if d[84:88] in F4 and max(struct.unpack("<II", d[12:20])) <= W}; ref = {}
for n, d in D.items(): t, w, h, k = laad(d); ref[n] = zie(t, w, h); dele(1, (U * 1)(t))
T = []; tot = 0; t0 = time.time()
while tot < DOEL:
    for n, d in D.items():
        t, w, h, k = laad(d); T.append((n, t, w, h, k)); tot += k
        if tot >= DOEL: break
t1 = time.time(); print("%d textures, %d MB, loaded in %.1f s" % (len(T), tot >> 20, t1 - t0)); vorig = None
for ronde in 1, 2, 3:
    f = [i for i, (n, t, w, h, k) in enumerate(T) if zie(t, w, h) != ref[n]]; g = collections.Counter(D[T[i][0]][84:88].decode() for i in f); print("look %d: %d wrong %s%s" % (ronde, len(f), dict(g), "" if vorig is None else ", the same ones: %s" % (f == vorig))); vorig = f
print("good" if not vorig else "WRONG")
if vorig: print("wrong ones are number", vorig[:14], "sizes", sorted(collections.Counter("%dx%d" % T[i][2:4] for i in vorig).items())[:8])
sys.exit(bool(vorig))
