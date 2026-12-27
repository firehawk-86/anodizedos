# loop.py SECONDS: walk and look around like a player, through the X test extension
import ctypes as C, sys, time, random
X = C.CDLL("libX11.so.6"); T = C.CDLL("libXtst.so.6"); X.XOpenDisplay.restype = C.c_void_p; X.XStringToKeysym.restype = C.c_ulong; X.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]; X.XKeysymToKeycode.restype = C.c_ubyte; X.XSync.argtypes = [C.c_void_p, C.c_int]
T.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]; T.XTestFakeRelativeMotionEvent.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_ulong]; d = X.XOpenDisplay(b":0")
def key(k, on): T.XTestFakeKeyEvent(d, X.XKeysymToKeycode(d, X.XStringToKeysym(k)), on, 0); X.XSync(d, 0)
def turn(dx, n):
    for _ in range(n): T.XTestFakeRelativeMotionEvent(d, dx, 0, 0); X.XSync(d, 0); time.sleep(.02)
random.seed(3); end = time.time() + float(sys.argv[1]); key(b"w", 1)
while time.time() < end: time.sleep(1.2); turn(random.choice((-14, 14, 9, -9)), random.randint(10, 45))
key(b"w", 0)
