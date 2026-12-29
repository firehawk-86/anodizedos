"""ingepakt-g5.py: (on the G5, over ssh, nothing on the screen) are compressed textures (S3TC: DXT1, 3 and 5) shown in the right colours? Found through Doom 3 on 2026-12-28.
Two ways in: blocks that are compressed already (as in a game's .dds files), and ordinary pixels that Mesa compresses itself. Each is drawn 1:1 and read back. Prints the average and largest difference per colour (0-255); exit code 1 when one is wrong."""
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
N = 64; t = (U * 1)()
def nieuw(w):
    gen(1, t); bind(0xDE1, t[0])
    for k, v in ((0x2801, 0x2600), (0x2800, 0x2600), (0x2802, 0x812F), (0x2803, 0x812F)): par(0xDE1, k, v)
nieuw(N); img(0xDE1, 0, 0x8058, N, N, 0, 0x1908, 0x1401, None); fb = (U * 1)(); ext("glGenFramebuffers", None, I, P)(1, fb); ext("glBindFramebuffer", None, U, U)(0x8D40, fb[0]); ext("glFramebufferTexture2D", None, U, U, U, U, I)(0x8D40, 0x8CE0, 0xDE1, t[0], 0)
assert ext("glCheckFramebufferStatus", U, U)(0x8D40) == 0x8CD5; fn(gl, "glViewport", None, I, I, I, I)(0, 0, N, N); fn(gl, "glEnable", None, U)(0xDE1); fn(gl, "glColor4f", None, F, F, F, F)(1, 1, 1, 1)
def teken():
    beg(7)
    for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)): tc(x, y); ver(2 * x - 1, 2 * y - 1)
    end(); buf = (C.c_ubyte * (N * N * 4))(); rp(0, 0, N, N, 0x1908, 0x1401, buf); return bytes(buf)
def los565(c): r, g, b = c >> 11, c >> 5 & 63, c & 31; return r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2
def uitpak(d, soort):
    """what the blocks mean by the book"""
    o = bytearray(N * N * 4); n = 8 if soort == 1 else 16
    for i in range(N * N // 16):
        k = d[i * n:i * n + n]; A = [255] * 16
        if soort == 3: v = int.from_bytes(k[:8], "little"); A = [(v >> 4 * j & 15) * 17 for j in range(16)]
        if soort == 5:
            p, q = k[0], k[1]; v = int.from_bytes(k[2:8], "little"); T = [p, q] + ([((7 - j) * p + j * q) // 7 for j in range(1, 7)] if p > q else [((5 - j) * p + j * q) // 5 for j in range(1, 5)] + [0, 255]); A = [T[v >> 3 * j & 7] for j in range(16)]
        c0, c1, ix = struct.unpack("<HHI", k[-8:]); e, f = los565(c0), los565(c1); T = [e, f] + ([tuple((2 * x + y) // 3 for x, y in zip(e, f)), tuple((x + 2 * y) // 3 for x, y in zip(e, f))] if c0 > c1 or soort != 1 else [tuple((x + y) // 2 for x, y in zip(e, f)), (0, 0, 0)])
        for j in range(16): x, y = i % (N // 4) * 4 + j % 4, i // (N // 4) * 4 + j // 4; o[(y * N + x) * 4:(y * N + x) * 4 + 4] = bytes(T[ix >> 2 * j & 3]) + bytes([A[j]])
    return bytes(o)
fout = 0
def oordeel(naam, zie, wil, marge, kan="RGBA"):
    global fout; v = {c: [abs(zie[i] - wil[i]) for i in range("RGBA".index(c), len(wil), 4)] for c in kan}; g = {c: sum(x) / len(x) for c, x in v.items()}; ok = max(g.values()) <= marge; fout += not ok
    print("%-5s %-42s %s" % ("good" if ok else "WRONG", naam, "  ".join("%s %5.1f/%3d" % (c, g[c], max(v[c])) for c in kan)), "" if ok else " first: seen %s wanted %s" % next((tuple(zie[i:i + 4]), tuple(wil[i:i + 4])) for i in range(0, len(wil), 4) if max(abs(zie[i + j] - wil[i + j]) for j in range(len(kan))) > 24))
r = random.Random(4); SOORT = {1: 0x83F0, 3: 0x83F2, 5: 0x83F3}
for s, f in SOORT.items():
    d = b""
    for i in range(N * N // 16):
        c0, c1 = sorted((r.randrange(65536), r.randrange(65536)), reverse=True); c0 += c0 == c1; d += (b"" if s == 1 else r.randbytes(8)) + struct.pack("<HHI", c0 & 65535, c1, r.randrange(1 << 32))
    nieuw(N); cimg(0xDE1, 0, f, N, N, 0, len(d), d); oordeel("DXT%d, blocks made before" % s, teken(), uitpak(d, s), 4, "RGB" if s == 1 else "RGBA")
huid = bytes(x for y in range(N) for q in range(N) for x in (150 + q, 90 + y // 2 + q // 4, 70 + y // 2, 255 - y * 2)); vlak = bytes((200, 120, 40, 255)) * (N * N)
for naam, bron in (("one colour", vlak), ("skin, soft change", huid)):
    for s, f in SOORT.items():
        nieuw(N); img(0xDE1, 0, f, N, N, 0, 0x1908, 0x1401, bron); assert not err(); n = I(); lvl(0xDE1, 0, 0x86A0, C.byref(n)); d = (C.c_ubyte * n.value)(); gci(0xDE1, 0, d); k = "RGB" if s == 1 else "RGBA"
        oordeel("DXT%d, packed by Mesa: %s" % (s, naam), teken(), bron, 6, k); oordeel("   the blocks Mesa made, by the book", uitpak(bytes(d), s), bron, 6, k)
print("good" if not fout else "%d WRONG" % fout); sys.exit(bool(fout))
