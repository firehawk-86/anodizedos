#!/bin/bash
# start153-g5.sh NAME fresh|again [MAX SECONDS] [perf]: (on the G5) start Firefox in a test home made from /tmp/kan/bron/NAME (fresh) or as it was left (again).
# Prints when the window is there, when the processors come to rest, and the seconds of processor time per process. Always closes its own Firefox.
# UJS = extra user.js lines, ENVX = extra environment, POL = other policies.json, URL = other page
N=$1; M=${3:-32}; B=/tmp/kan/start153; H=$B/$N; export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 RADEON_DEBUG=nocmask
mkdir -p $B; pgrep -x firefox >/dev/null && { echo "another Firefox is running"; exit 1; }
[ "$2" = fresh ] && { rm -rf $H; cp -a /tmp/kan/bron/$N $H; sync; }; export HOME=$H; [ -n "$UJS" ] && echo "$UJS" > $H/.mozilla/firefox/poweros.default/user.js
stop() { kill $f 2>/dev/null; for i in $(seq 16); do kill -0 $f 2>/dev/null || return; sleep .5; done; kill -9 $f; }
s=$(date +%s%N); T() { echo $(( ($(date +%s%N)-s)/1000000 )); }
# in a mount namespace of its own: the test home lies over /home/power (so all paths are as for the real user, whose own files stay out of reach) and POL = a settings file lies over the live one
sudo unshare -m --propagation private bash -c 'mount --bind "$1" /home/power && { [ -z "$2" ] || mount --bind "$2" /etc/firefox/policies/policies.json; } && cd / && exec setpriv --reuid 1000 --regid 1000 --init-groups env HOME=/home/power $3 /usr/bin/firefox --no-remote ${4:-file:///tmp/snelheid/leeg.html}' x "$H" "$POL" "$ENVX" "$URL" > $B/$N.log 2>&1 &
f=; for i in $(seq 60); do f=$(pgrep -o -x firefox) && break; sleep .05; done; [ -n "$f" ] || { echo "Firefox did not start"; tail -3 $B/$N.log; exit 1; }; trap stop EXIT; trap "exit 1" HUP TERM PIPE INT
[ "$4" = perf ] && { sudo /tmp/spelers/perf/usr/bin/perf record -q -e cpu-clock -F 199 ${PG:+-g} -t $f --per-thread -o $B/perf.data -- sleep $((M-6)) >/dev/null 2>&1 & }
python3 - $f $M $s <<'P' &
import os,sys,time,subprocess,glob
f,M,s=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]); T=lambda:time.time()-s/1e9; hz=100
def procs():
    r={}
    for d in glob.glob('/proc/[0-9]*/stat'):
        try: x=open(d).read()
        except OSError: continue
        pid=int(x.split()[0]); a=x[x.rindex(')')+2:].split(); r[pid]=(x[x.index('(')+1:x.rindex(')')],int(a[1]),(int(a[11])+int(a[12]))/hz)
    kids={f}
    for _ in range(3): kids|={p for p,v in r.items() if v[1] in kids}
    return {p:(r[p][0],r[p][2]) for p in kids if p in r}
win=None; hist=[]; last={}; tot={}; lt=T(); rest=None
while T()<M:
    if win is None:
        if subprocess.run(['xdotool','search','--onlyvisible','--class','firefox'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout.strip(): win=T(); print('window %.1f s'%win,flush=True)
        time.sleep(.15)
    else: time.sleep(.3)
    if T()-lt<1: continue
    print('.',end='',flush=True)   # a cut connection is noticed here: then this ends and the script closes its Firefox
    n=T(); p=procs(); d={}
    for k,(c,v) in p.items(): d[('main' if k==f else c)]=d.get('main' if k==f else c,0)+v-last.get(k,0); tot[('main' if k==f else c)]=tot.get('main' if k==f else c,0)+v-last.get(k,0)
    last={k:v[1] for k,v in p.items()}; hist.append((n,100*sum(d.values())/(n-lt),100*d.get('main',0)/(n-lt),100*d.get('WebExtensions',0)/(n-lt))); lt=n
    if rest is None and win and len(hist)>4 and all(h[1]<25 for h in hist[-4:]): rest=hist[-4][0]; 
print()
print('rest',('%.1f s'%rest) if rest else 'not within %d s'%M); print('all/main/ext %:',' '.join('%d:%d/%d/%d'%(h[0],h[1],h[2],h[3]) for h in hist)); print('processor time:',', '.join('%s %.1f s'%(k,v) for k,v in sorted(tot.items(),key=lambda x:-x[1])[:7]))
P
wait $!   # not in the foreground: a signal must be able to interrupt it
