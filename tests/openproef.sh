#!/bin/bash
# [NIEUW=FOLDER] openproef.sh [N] [PROGRAM ...], ON the G5 in the session of who is logged in: seconds from the command until the first window is on the screen, N times each, the middle one. Closes only the windows it opened itself.
# NIEUW: a folder with other libraries: each round once with the ones of the system and once with those, so that both see the same moment.
export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus GTK_MODULES= ; N=${1:-5}; shift; [ $# -gt 0 ] || set -- mousepad xfce4-terminal thunar galculator atril xfce4-settings-manager
python3 -I - $N "$@" <<'P'
import subprocess as S,sys,time,os,signal
N=int(sys.argv[1])
def wins(): 
    r=S.run(["wmctrl","-lp"],capture_output=True,text=True).stdout.split("\n"); return {l.split()[0] for l in r if l}
for prog in sys.argv[2:]:
    c=dict(mousepad=["mousepad","--disable-server"],thunar=["thunar",os.path.expanduser("~")]).get(prog,[prog])
    if prog=="anode":    # an empty profile of its own, twice opened before, so that nothing is made for the first time
        q="/tmp/kan/openprofiel"; c=["firefox","--no-remote","--new-instance","--profile",q,"about:blank"]
    if prog=="writer": c=["soffice","-env:UserInstallation=file:///tmp/kan/openwriter","--norestore","--nologo","--writer"]
    if prog=="xfce4-terminal": c=[prog,"--disable-server"]
    V=[("",None)]+([("new",os.environ["NIEUW"])] if os.environ.get("NIEUW") else []); t={v:[] for v,_ in V}
    for i in range(N):
        for v,lib in V:
            e=dict(os.environ); e.pop("NIEUW",None)
            if lib: e["LD_LIBRARY_PATH"]=lib
            a=wins(); s=time.time(); p=S.Popen(c,stdout=S.DEVNULL,stderr=S.DEVNULL,start_new_session=True,env=e); n=set()
            while time.time()-s<30 and not n: time.sleep(.01); n=wins()-a
            t[v].append(time.time()-s if n else 99); time.sleep(.45)
            for w in n: S.run(["wmctrl","-ic",w])
            try: p.wait(9)
            except S.TimeoutExpired: os.killpg(p.pid,signal.SIGTERM); p.wait()
            time.sleep(.2)
    m={v:sorted(x)[N//2] for v,x in t.items()}
    print(f"{prog:24}"+"   ".join(f"{v or 'system'} {m[v]:.3f} (best {min(t[v]):.3f})" for v,_ in V)+(f"   {100*(m['new']/m['']-1):+.0f}%" if len(V)>1 else ""),flush=True)
P
