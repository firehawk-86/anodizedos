# sluit.py TITLE: ask the window with this title to close (WM_DELETE_WINDOW), as its red button does
import ctypes,sys,subprocess,re
X=ctypes.CDLL('libX11.so.6'); X.XOpenDisplay.restype=ctypes.c_void_p
for f in('XInternAtom',): getattr(X,f).restype=ctypes.c_ulong; 
X.XInternAtom.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
class M(ctypes.Structure): _fields_=[('type',ctypes.c_int),('serial',ctypes.c_ulong),('send',ctypes.c_int),('dpy',ctypes.c_void_p),('win',ctypes.c_ulong),('mt',ctypes.c_ulong),('fmt',ctypes.c_int),('l',ctypes.c_long*5)]
class E(ctypes.Union): _fields_=[('m',M),('pad',ctypes.c_long*24)]
d=X.XOpenDisplay(None)
ids=re.findall('0x[0-9a-f]+',subprocess.run(['xprop','-root','_NET_CLIENT_LIST'],capture_output=True,text=True).stdout)
for i in ids:
    if sys.argv[1] in subprocess.run(['xprop','-id',i,'WM_NAME'],capture_output=True,text=True).stdout:
        e=E(); e.m.type=33; e.m.win=int(i,16); e.m.mt=X.XInternAtom(d,b'WM_PROTOCOLS',0); e.m.fmt=32; e.m.l[0]=X.XInternAtom(d,b'WM_DELETE_WINDOW',0)
        X.XSendEvent.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_long,ctypes.c_void_p]; X.XSendEvent(d,int(i,16),0,0,ctypes.byref(e)); X.XFlush.argtypes=[ctypes.c_void_p]; X.XFlush(d); print('asked',i)
