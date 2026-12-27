#!/bin/bash
# ublock-stap.sh XPI: start with the ready-made profile and a uBlock that reports every step to our own server (emulator); shows when the lists are ready and whether adverts are stopped after that. Runs by itself in the emulator; read later with: tests/vssh cat /tmp/stap.txt
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; 
timeout 30 tests/vssh 'for p in $(pgrep -f "[b]ash /tmp/stap") $(pgrep -f "[p]ython3 s.py"); do kill -9 $p; done; pkill -9 -x firefox; sleep 1; rm -rf /tmp/nh /tmp/www.log /tmp/stap.txt; mkdir -p /tmp/nh /tmp/www' || :
tar cf - -C overlay/etc/skel .mozilla | timeout 30 tests/vssh 'tar xf - -C /tmp/nh'
# our changed copy has no valid signature: only the system folder may hold such an add-on (emulator only)
timeout 25 tests/vssh 'rm -f /tmp/nh/.mozilla/firefox/poweros.default/extensions/uBlock0*; D="/usr/share/mozilla/extensions/{ec8030f7-c20a-464f-9b0e-13a3a9e97384}"; sudo mkdir -p "$D"; sudo sh -c "cat > \"$D/uBlock0@raymondhill.net.xpi\""; sed -i s/autoDisableScopes.*/autoDisableScopes\",0\)\;/ /tmp/nh/.mozilla/firefox/poweros.default/prefs.js; tail -1 /tmp/nh/.mozilla/firefox/poweros.default/prefs.js' < $1
timeout 15 tests/vssh 'cat > /tmp/stap.sh; DUUR='${DUUR:-25}' setsid nohup bash /tmp/stap.sh > /tmp/stap.log 2>&1 < /dev/null & sleep 1' <<'V'
export HOME=/tmp/nh; cd /tmp/www; echo 'user_pref("xpinstall.signatures.required", false);' > /tmp/nh/.mozilla/firefox/poweros.default/user.js; rm -f /tmp/www.log
grep -q proefplaats /etc/hosts || echo '127.0.0.1 ad.doubleclick.net pagead2.googlesyndication.com proefplaats.test' | sudo tee -a /etc/hosts >/dev/null
cat > index.html <<'H'
<!doctype html><title>proef</title><script>var n=0; function v(){ n++; for (const u of ['127.0.0.1:8099/gewoon.png','ad.doubleclick.net:8099/reclame1','pagead2.googlesyndication.com:8099/reclame2','proefplaats.test:8099/gewoon2.png']) { const i=new Image(); i.src='http://'+u+'?'+n; } } v(); setInterval(v,10000);</script>
H
cat > s.py <<'P'
import http.server,time,urllib.parse
T=time.time()
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(s):
        open('/tmp/www.log','a').write('%4d %s\n'%(time.time()-T,urllib.parse.unquote(s.path)))
        if s.path=='/': return super().do_GET()
        s.send_response(204); s.send_header('Access-Control-Allow-Origin','*'); s.end_headers()
    def log_message(*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8099),H).serve_forever()
P
python3 s.py & w=$!; sleep 1; firefox --headless http://127.0.0.1:8099/ >/tmp/nh2.log 2>&1 & 
for i in $(seq 120); do sleep 5; [ $(grep -c 'gewoon2' /tmp/www.log) -gt 0 ] && grep -q 'All ready' /tmp/www.log && { sleep ${DUUR:-25}; break; }; done
{ cat /tmp/www.log; echo "uBlock $(ps -o time= -p $(pgrep -x WebExtensions | head -1)), firefox $(ps -o time= -p $(pgrep -x firefox | head -1))"; } > /tmp/stap.txt; kill $w; for p in $(pgrep -x firefox); do kill $p; done; sudo rm -rf /usr/share/mozilla/extensions/{ec8030f7-c20a-464f-9b0e-13a3a9e97384}/uBlock0*
V
