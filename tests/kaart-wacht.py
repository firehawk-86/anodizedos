"""kaart-wacht.py [SECONDS] (on the G5): follows a game on the Radeon: temperature, how busy the card is, processor. Reads only; above 85 C it asks the game to stop. Ends 8 s after the game has gone."""
import fcntl, struct, ctypes, os, sys, time, glob, subprocess
end=time.time()+int(sys.argv[1] if len(sys.argv)>1 else 1200); G=("ioquake3","openarena","dhewm3")
f=os.open("/dev/dri/renderD128",os.O_RDWR); R=(6<<29)|(16<<16)|(0x64<<8)|0x67
def info(n,x=0):
    v=ctypes.c_uint32(x)
    try: fcntl.ioctl(f,R,struct.pack("=IIQ",n,0,ctypes.addressof(v))); return v.value
    except OSError: return 0
def game():
    for c in glob.glob("/proc/[0-9]*/comm"):
        try:
            if open(c).read().strip() in G and open(c[:-4]+"cmdline").read(): return int(c.split("/")[2])
        except OSError: pass
def cpu(): a=list(map(int,open("/proc/stat").readline().split()[1:8])); return sum(a),a[3]+a[4]
seen=0; gone=0; top=0; hot=0; print("waiting for a game, card %d C"%(info(0x21)//1000),flush=True)
while time.time()<end:
    p=game(); c0=cpu(); b=0
    for i in range(200): b+=info(0x24,0x8010)>>31; time.sleep(.01)
    c1=cpu(); t=info(0x21)//1000
    if p:
        gone=0; top=max(top,t); seen or print("game started",flush=True); seen+=1
        if seen%3==1: print("%s  card %d C, busy %d%%, processors %d%%, engine %d MHz"%(time.strftime("%T"),t,b/2,100-100*(c1[1]-c0[1])/max(1,c1[0]-c0[0]),info(0x22)),flush=True)
        hot=hot+1 if t>85 else 0
        if hot>1: print("TOO HOT, game stopped",flush=True); os.kill(p,15); hot=-10
    elif seen:
        gone+=1
        if gone>3: break
print("end: highest %d C, game seen for about %d s"%(top,seen*2)); print(subprocess.run("sudo -n dmesg | tail -4 | cut -c1-150",shell=True,capture_output=True,text=True).stdout)
