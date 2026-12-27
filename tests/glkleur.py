#!/usr/bin/python3
"""GL colour test: window cleared to orange FF8000 by OpenGL; prints the visual that GLX picks. Usage: glkleur.py SECONDS"""
import ctypes as C, sys, time
X, G = C.CDLL("libX11.so.6"), C.CDLL("libGL.so.1"); P = C.c_void_p; L = C.c_ulong
class VI(C.Structure): _fields_ = [("visual", P), ("vid", L), ("screen", C.c_int), ("depth", C.c_int), ("cls", C.c_int), ("r", L), ("g", L), ("b", L), ("n", C.c_int), ("bits", C.c_int)]
class SA(C.Structure): _fields_ = [("bp", L), ("bg", L), ("bdp", L), ("bd", L), ("bitg", C.c_int), ("wing", C.c_int), ("bs", C.c_int), ("pl", L), ("px", L), ("su", C.c_int), ("em", C.c_long), ("dn", C.c_long), ("ov", C.c_int), ("cm", L), ("cur", L)]
X.XOpenDisplay.restype = P; X.XDefaultRootWindow.restype = L; X.XCreateColormap.restype = L; X.XCreateWindow.restype = L; G.glXChooseVisual.restype = C.POINTER(VI); G.glXCreateContext.restype = P; G.glGetString.restype = C.c_char_p
d = P(X.XOpenDisplay(None)); r = X.XDefaultRootWindow(d); v = G.glXChooseVisual(d, 0, (C.c_int * 10)(4, 5, 8, 8, 9, 8, 10, 8, 12, 0)) or sys.exit("no GLX visual")
i = v.contents; print(f"visual {i.vid:#x} depth {i.depth} masks {i.r:x} {i.g:x} {i.b:x}", flush=True)
a = SA(ov=1, bd=0, cm=X.XCreateColormap(d, L(r), P(i.visual), 0)); w = L(X.XCreateWindow(d, L(r), 100, 100, 400, 300, 0, i.depth, 1, P(i.visual), L(1 << 9 | 1 << 13 | 1 << 3), C.byref(a)))
X.XMapRaised(d, w); X.XSync(d, 0); c = P(G.glXCreateContext(d, v, None, 1)); G.glXMakeCurrent(d, w, c); print(G.glGetString(0x1F01).decode(), flush=True)
t = time.time() + float(sys.argv[1])
while time.time() < t: G.glClearColor(C.c_float(1), C.c_float(128 / 255), C.c_float(0), C.c_float(1)); G.glClear(0x4000); G.glXSwapBuffers(d, w); G.glFinish(); time.sleep(.3)
