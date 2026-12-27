#!/bin/bash
# vid.sh "file:w:h,file:w:h" [g5|CONTAINER]: how smoothly does Firefox play these clips (from build/clips)? out of sight, in an empty profile; also shows which threads worked
cd ~/Work/poweros; W=${2:-g5}; [ $W = g5 ] && G=tests/g5ssh || { export VM=$W; G=tests/vssh; }
P=${PAGE:-vid.html}; F=$(echo "$1" | tr ',' '\n' | cut -d: -f1 | sort -u); tar cf - -C tests/snelheid $P $([ $P = vid.html ] && echo "-C ../../build/clips $F") | $G 'mkdir -p /tmp/kan && tar xf - -C /tmp/kan'
timeout ${MAX:-56} $G "export $ENVX P='$P' H='${HEAD---headless}' L='$1' PREFS='$PREFS' DISPLAY=:0 RADEON_DEBUG=nocmask; bash -s" <<'V'
cd /tmp/kan; rm -rf pv uit.txt meet.txt; mkdir pv; printf 'user_pref("browser.aboutwelcome.enabled",false);user_pref("media.autoplay.default",0);user_pref("datareporting.policy.dataSubmissionEnabled",false);user_pref("browser.shell.checkDefaultBrowser",false);%s\n' "$PREFS" > pv/user.js
cat > sv.py <<'P'
import http.server,subprocess,threading,time,glob,os
def threads():
    r={}
    for f in glob.glob('/proc/[0-9]*/task/[0-9]*/stat'):
        try: s=open(f).read(); e=open('/proc/'+f.split('/')[2]+'/cmdline').read()
        except OSError: continue
        if '/tmp/kan/pv' in e or 'contentproc' in e: a=s[s.rindex(')')+2:].split(); r[f]=(s[s.index('(')+1:s.rindex(')')],int(a[11])+int(a[12]))
    return r
def meet(n):
    a=threads(); time.sleep(4.5); b=threads(); d=sorted(((b[k][1]-a.get(k,(0,0))[1])/4.5,b[k][0]) for k in b)[::-1][:7]; open('/tmp/kan/meet.txt','a').write(n+': '+', '.join('%s %d%%'%(x,p) for p,x in d if p>2)+'\n')
class S(http.server.SimpleHTTPRequestHandler):
    def do_GET(s):
        if s.path.startswith('/meet'): threading.Thread(target=meet,args=(s.path[6:],)).start(); s.send_response(204); s.end_headers(); return
        super().do_GET()
    def do_POST(s): open('/tmp/kan/uit.txt','wb').write(s.rfile.read(int(s.headers['Content-Length']))); s.send_response(204); s.end_headers()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8078),S).serve_forever()
P
python3 sv.py & w=$!; sleep 1; /usr/bin/firefox $H --no-remote --profile /tmp/kan/pv "http://127.0.0.1:8078/$P#$L" >ffv.log 2>&1 & f=$!; for i in $(seq 100); do [ -s uit.txt ] && break; sleep .5; done; cat uit.txt meet.txt; kill $f $w
V
