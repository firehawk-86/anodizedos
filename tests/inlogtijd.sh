#!/bin/bash
# inlogtijd.sh VM LABEL [SECONDS]: how long is the processor busy after a login? Logs out when somebody is in, logs in with the test account, and writes down in the machine itself what runs.
# Prints: seconds from the start of the session until the bar, the wallpaper and the dock run, and until the processor is at least half idle for 3 s (the desktop answers at once from then on).
cd "$(dirname "$0")/.."; export VU=$(cut -d: -f1 tests/testaccount) VM=$1; L=$2; N=${3:-60}; W=$(cut -d: -f2- tests/testaccount)
timeout 12 tests/vssh 'export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; pgrep -x xfce4-session >/dev/null && { xfconf-query -c xfce4-session -p /general/SaveOnExit -n -t bool -s false; xfce4-session-logout --logout --fast; }' >/dev/null 2>&1
for i in $(seq 25); do sleep 1; timeout 6 tests/vssh 'pgrep -x xfce4-session >/dev/null || { pgrep -f "lightdm-gtk-greete[r]" >/dev/null && exit 7; }' >/dev/null 2>&1; [ $? = 7 ] && break; done; sleep ${WACHT:-10}
timeout $((N + 25)) tests/vssh "python3 -I - $N" <<'P' > tests/run/inlogtijd-$L.txt &
import os,sys,time
N=int(sys.argv[1]); HZ=os.sysconf("SC_CLK_TCK"); seen={}; oud=max(int(p) for p in os.listdir("/proc") if p.isdigit())-50; idle=[]; t0=None; end=time.time()+N+15
WHO={"xfce4-panel":"bar","xfdesktop":"wallpaper","plank":"dock","xfwm4":"windows"}
def up(): return float(open("/proc/uptime").read().split()[0])
def cpu():
    v=list(map(int,open("/proc/stat").readline().split()[1:9])); return sum(v),v[3]+v[4]
a=cpu()
while time.time()<end:
    time.sleep(.5); b=cpu(); d=max(1,b[0]-a[0]); s=(b[1]-a[1])/d; a=b; now=up()
    for p in os.listdir("/proc"):
        if not p.isdigit() or seen.get(p,("",0))[0] in WHO or int(p)<oud: continue
        try: f=open("/proc/%s/stat"%p).read()
        except OSError: continue
        n=f[f.index("(")+1:f.rindex(")")]; st=int(f[f.rindex(")")+2:].split()[19])/HZ; seen[p]=(n,st)
        if n=="xfce4-session" and t0 is None: t0=st
    if t0: idle.append((now-t0,s))
    if t0 and now-t0>N: break
first={}
for n,st in seen.values():
    if t0 and n in WHO and st>=t0-1: first.setdefault(WHO[n],round(st-t0,1))
rest=next((t for i,(t,s) in enumerate(idle) if t>3 and len(idle)>i+6 and all(x>=.5 for _,x in idle[i:i+6])),None)
busy=lambda m: round(sum((1-s)*.5 for t,s in idle if t<=m),1)
print("starts",first,"| quiet after",rest and round(rest,1),"s | busy seconds in the first 15/30/%d:"%N,busy(15),busy(30),busy(N))
P
sleep 3; bash tests/typ.sh $VM "$W" ret >/dev/null 2>&1; wait; echo "== $L: $(cat tests/run/inlogtijd-$L.txt)"
