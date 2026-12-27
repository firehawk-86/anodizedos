#!/bin/bash
# start153-blok.sh [URL]   (POL = other policies.json, NEW = other start profile): is the protection there in the very first start with build/skel153-nieuw? A page asks every 5 s for advert addresses (pointed at this server in the emulator's /etc/hosts) and ordinary pictures, all with the same path on the same server, only the name of the computer differs (each name on its own line in /etc/hosts: on one line they count as nicknames of the first, and uBlock sees through nicknames of advert servers); the web server writes down what arrives. With URL: open that page and make a picture (tests/run/blok.png)
cd ~/Work/poweros; export VM=${VM:-pwr-start153}; timeout 30 tests/vssh 'for p in $(pgrep -x firefox); do kill $p; done; for i in 1 2 3 4 5 6 7 8 9 10; do pgrep -x firefox >/dev/null || break; sleep 1; done; rm -rf ~/.mozilla ~/.cache/mozilla; sudo tee /etc/firefox/policies/policies.json >/dev/null' < ${POL:-build/policies.start153.json}
tar cf - -C ${NEW:-build/skel153-nieuw} .mozilla .cache | timeout 60 tests/vssh 'tar xpf - -C ~'; for o in overlay overlay-prive; do tar cf - -C $o/etc/skel .cache/mozilla/firefox/poweros.default/safebrowsing | timeout 40 tests/vssh 'tar xpf - -C ~'; done
{ echo "URL='$1'"; cat <<'V'
export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; rm -rf /tmp/www; mkdir -p /tmp/www; cd /tmp/www
cat > index.html <<'H'
<!doctype html><title>proef</title><script>var n=0; function v(){ n++; for (const u of ['10.0.2.15','ad.doubleclick.net','pagead2.googlesyndication.com','proefplaats.nl']) { const i=new Image(); i.src='http://'+u+':8099/plaatje?'+n; } } v(); setInterval(v,5000);</script>
H
cat > s.py <<'P'
import http.server,time
class H(http.server.SimpleHTTPRequestHandler):
    def log_request(s,*a): open('/tmp/www.log','a').write('%d %s\n'%(time.time(),s.headers.get('Host','').split(':')[0]+s.path))
    def log_message(s,*a): pass
http.server.HTTPServer(('0.0.0.0',8099),H).serve_forever()
P
sudo sed -i '/proefplaats/d;/doubleclick/d;/syndication/d' /etc/hosts; printf '10.0.2.15 %s\n' ad.doubleclick.net pagead2.googlesyndication.com proefplaats.nl | sudo tee -a /etc/hosts >/dev/null; pkill -f '[s]\.py'; python3 s.py 2>/dev/null & w=$!; sleep 1; : > /tmp/www.log; b=$(date +%s); firefox ${URL:-http://10.0.2.15:8099/} >/tmp/nh2.log 2>&1 & f=$!; sleep 100
echo "seconds after the start -> how often each address arrived"; awk -v b=$b '{split($2,a,"?"); c[a[1]]++; if(!(a[1] in e)) e[a[1]]=$1-b} END{for(i in c) print "  "i": "c[i]" times, first after "e[i]" s"}' /tmp/www.log
[ -n "$URL" ] && ffmpeg -loglevel error -y -f x11grab -i :0 -frames:v 1 /tmp/blok.png; kill $f $w; for i in $(seq 20); do kill -0 $f 2>/dev/null || break; sleep 1; done; echo KLAAR
V
} | timeout 20 tests/vssh 'cat > /tmp/blok.sh; setsid nohup bash /tmp/blok.sh > /tmp/blok.log 2>&1 < /dev/null & sleep .5'; echo "look with: VM=$VM tests/vssh cat /tmp/blok.log"
