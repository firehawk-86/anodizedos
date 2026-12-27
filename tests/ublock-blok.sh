#!/bin/bash
# ublock-blok.sh: does the ready-made uBlock block? A local page asks for ordinary pictures and for advert addresses; the web server's log shows what really arrived. Also: what does Firefox still do at the SECOND start (CPU per thread)?
# uses /tmp/nh of ublock-proef.sh in the emulator (run that first)
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; timeout 260 tests/vssh 'bash -s' <<'V'
export HOME=/tmp/nh; cd /tmp; for p in $(pgrep -x firefox); do kill $p; done; sleep 4; rm -rf /tmp/www; mkdir -p /tmp/www; cat > /tmp/www/index.html <<'H'
<!doctype html><title>proef</title><img src="/gewoon.png"><img src="/ad-banner.png"><img src="/adbanner.gif"><img src="/ads/banner.gif"><img src="/banner_ads/x.gif"><img src="/adserver/x.gif"><img src="http://doubleclick.net:8099/dc.gif"><script src="/googleads.js"></script><script src="/js/adsense.js"></script><script src="/gewoon.js"></script>
H
cat > /tmp/www/s.py <<'P'
import http.server,sys
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,f,*a): open('/tmp/www.log','a').write(s.headers.get('Host','')+' '+s.path+'\n')
http.server.HTTPServer(('127.0.0.1',8099),H).serve_forever()
P
rm -f /tmp/www.log; (cd /tmp/www; exec python3 s.py) & w=$!; sleep 2
setsid firefox --headless http://127.0.0.1:8099/ >/tmp/nh2.log 2>&1 & s=$SECONDS
for i in 1 2 3 4 5 6 7 8; do sleep 10; f=$(pgrep -x firefox | head -1); p=$(pgrep -x WebExtensions | head -1); echo "$((SECONDS-s)) s: WebExtensions $(( $(cut -d' ' -f14 /proc/${p:-self}/stat)/100 )) s, firefox $(( $(cut -d' ' -f14 /proc/$f/stat)/100 )) s"; done
echo "arrived:"; sort /tmp/www.log | uniq -c; f=$(pgrep -x firefox | head -1); top -H -b -n2 -d8 -w 110 -p $f | awk '/^top/{n++} n==2' | sed -n '7,14p'
kill $w; for p in $(pgrep -x firefox); do kill $p; done
V
