#!/bin/bash
# ublock-blok2.sh: does the ready-made uBlock block? A page asks again every 10 s for advert addresses (doubleclick and googlesyndication, pointed at this server in the emulator's /etc/hosts) and ordinary pictures; the web server writes down what arrives, with the time.
# Two starts of the same profile: the first of a new user, and one after a tidy stop. PREFS="..." = extra user.js lines.
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; tar cf - -C overlay/etc/skel .mozilla | timeout 20 tests/vssh 'for p in $(pgrep -f "[b]ash /tmp/stap") $(pgrep -f "[p]ython3 s.py"); do kill -9 $p; done; pkill -9 -x firefox; sudo rm -rf /usr/share/mozilla/extensions/*/uBlock0*; sleep 1; rm -rf /tmp/nh /tmp/www /tmp/www.log; mkdir /tmp/nh /tmp/www; tar xf - -C /tmp/nh'
{ echo "PREFS='$PREFS'"; cat <<'V'
export HOME=/tmp/nh; cd /tmp/www; echo "$PREFS" > /tmp/nh/.mozilla/firefox/poweros.default/user.js
cat > index.html <<'H'
<!doctype html><title>proef</title><script>var n=0; function v(){ n++; for (const u of ['127.0.0.1:8099/gewoon.png','ad.doubleclick.net:8099/reclame1','pagead2.googlesyndication.com:8099/reclame2','proefplaats.test:8099/gewoon2.png']) { const i=new Image(); i.src='http://'+u+'?'+n; } } v(); setInterval(v,10000);</script>
H
cat > s.py <<'P'
import http.server,time
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,f,*a): open('/tmp/www.log','a').write('%d %s\n'%(time.time(),s.path))
http.server.HTTPServer(('127.0.0.1',8099),H).serve_forever()
P
echo '127.0.0.1 ad.doubleclick.net pagead2.googlesyndication.com proefplaats.test' | sudo tee -a /etc/hosts >/dev/null; python3 s.py 2>/dev/null & w=$!; sleep 2
for r in $(seq ${R:-1}); do : > /tmp/www.log; b=$(date +%s); setsid firefox --headless http://127.0.0.1:8099/ >/tmp/nh2.log 2>&1 &
sleep 85; b=$(($(date +%s)-85)); echo "start $r: seconds after start -> what arrived"; awk -v b=$b '{split($2,a,"?"); k=int(($1-b)/10)*10; s[k]=s[k]" "a[1]} END{for(i=0;i<110;i+=10) if(s[i]) print "  "i": "s[i]}' /tmp/www.log
f=$(pgrep -x firefox | head -1); echo "  firefox $(ps -o time= -p $f), uBlock $(ps -o time= -p $(pgrep -x WebExtensions | head -1)); busiest: $(top -H -b -n1 -w 110 -p $f | sed -n '8,11p' | awk '{print $11,$12,$13}' | tr '\n' ',')"; kill $f; for i in 1 2 3 4 5 6 7 8; do kill -0 $f 2>/dev/null || break; sleep 1; done; done; kill $w
V
} | timeout 15 tests/vssh 'cat > /tmp/blok.sh; rm -f /tmp/blok.txt; setsid nohup sh -c "bash /tmp/blok.sh > /tmp/blok.part 2>&1; mv /tmp/blok.part /tmp/blok.txt" > /dev/null 2>&1 < /dev/null & sleep 1'
echo 'started; read later: tests/vssh cat /tmp/blok.txt'
