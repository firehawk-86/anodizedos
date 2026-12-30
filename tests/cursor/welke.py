#!/usr/bin/python3
# welke.py SECONDS: every 50 ms, which cursor picture X shows (size, hot spot, number of colours, checksum), and every change with its time. For the loading cursor of the start of a program.
import ctypes as C, sys, time, zlib
class I(C.Structure): _fields_ = [("x", C.c_short), ("y", C.c_short), ("w", C.c_ushort), ("h", C.c_ushort), ("xh", C.c_ushort), ("yh", C.c_ushort), ("serial", C.c_ulong), ("px", C.POINTER(C.c_ulong)), ("atom", C.c_ulong), ("name", C.c_char_p)]
X = C.CDLL("libX11.so.6"); F = C.CDLL("libXfixes.so.3"); X.XOpenDisplay.restype = C.c_void_p; F.XFixesGetCursorImage.restype = C.POINTER(I); F.XFixesGetCursorImage.argtypes = [C.c_void_p]; X.XFree.argtypes = [C.c_void_p]
F.XFixesQueryExtension.argtypes = [C.c_void_p, C.c_void_p, C.c_void_p]; d = X.XOpenDisplay(None); a = C.c_int(); b = C.c_int(); F.XFixesQueryExtension(d, C.byref(a), C.byref(b)); t0 = time.time(); oud = None
while time.time() - t0 < float(sys.argv[1]):
    c = F.XFixesGetCursorImage(d); i = c.contents; p = [i.px[k] & 0xffffffff for k in range(i.w * i.h)]
    kleur = sum(1 for v in p if v >> 24 > 128 and max(v >> 16 & 255, v >> 8 & 255, v & 255) - min(v >> 16 & 255, v >> 8 & 255, v & 255) > 60); wit = sum(1 for v in p if v >> 24); s = (i.name, i.w, i.h, i.xh, i.yh, kleur > 10)
    if s != oud: print(f"{time.time() - t0:6.2f} s  {(i.name or b'').decode() or '-'}  {i.w}x{i.h} hot {i.xh},{i.yh}  {'coloured' if s[5] else 'black/white/grey'}  {wit} dots", flush=True); oud = s
    X.XFree(c); time.sleep(0.05)
