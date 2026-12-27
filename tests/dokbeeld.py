#!/usr/bin/python3
# dokbeeld.py: (on the G5) moves the mouse over the dock and counts how often the dock really shows a new picture (XDamage), with the longest pause between two; smoothness instead of processor time
import ctypes as c, subprocess, time, select, sys
X=c.CDLL("libX11.so.6"); D=c.CDLL("libXdamage.so.1"); P,U,I=c.c_void_p,c.c_ulong,c.c_int
X.XOpenDisplay.restype=P; X.XOpenDisplay.argtypes=[P]; X.XPending.argtypes=[P]; X.XNextEvent.argtypes=[P,P]; X.XFlush.argtypes=[P]; X.XConnectionNumber.argtypes=[P]
D.XDamageQueryExtension.argtypes=[P,P,P]; D.XDamageCreate.argtypes=[P,U,I]; D.XDamageCreate.restype=U; D.XDamageSubtract.argtypes=[P,U,U,U]
d=X.XOpenDisplay(None); e,r=I(),I(); D.XDamageQueryExtension(d,c.byref(e),c.byref(r))
w=[int(l.split()[0],16) for l in subprocess.run("wmctrl -l",shell=True,capture_output=True,text=True).stdout.splitlines() if l.split()[-1]=="plank"][0]
g=subprocess.run(["xdotool","getdisplaygeometry"],capture_output=True,text=True).stdout.split(); W,H=int(g[0]),int(g[1]); dm=D.XDamageCreate(d,w,3); X.XFlush(d)
def round_(name,script,secs):
    p=subprocess.Popen(["xdotool","-"],stdin=subprocess.PIPE,text=True); p.stdin.write(script); p.stdin.close(); t=[]; s=time.time(); ev=c.create_string_buffer(192)
    while time.time()-s<secs:
        while X.XPending(d):
            X.XNextEvent(d,ev)
            if c.cast(ev,c.POINTER(I))[0]==e.value: t.append(time.time()); D.XDamageSubtract(d,dm,0,0); X.XFlush(d)
        select.select([X.XConnectionNumber(d)],[],[],.004)
    f=[t[0]] if t else []
    for x in t:
        if x-f[-1]>.004: f.append(x)
    q=sorted(b-a for a,b in zip(f,f[1:])); n=len(q)
    print("%-10s %3d pictures in %.1f s, usual gap %.0f ms, 95%% under %.0f ms, longest %s ms"%(name,len(f),f[-1]-f[0],1e3*q[n//2],1e3*q[int(n*.95)],"/".join("%.0f"%(1e3*v) for v in q[-3:])) if n>3 else name+": %d pictures"%len(f))
y=H-35; x0=W//2-330; line=lambda n,step:"".join("mousemove %d %d\nsleep 0.016\n"%(x0+i*step,y) for i in range(n))
round_("slow",line(130,5),2.6); round_("fast",line(44,15)+"".join("mousemove %d %d\nsleep 0.016\n"%(x0+660-i*15,y) for i in range(44)),2)
round_("in and out","".join("mousemove %d %d\nsleep 0.3\nmousemove %d %d\nsleep 0.3\n"%(W//2,y,W//2,H-300) for i in range(4)),3)
