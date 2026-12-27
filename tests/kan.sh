#!/bin/bash
# kan.sh [g5|CONTAINER] [headless|scherm]: run tests/snelheid/kan.html (which browser features work?) in Firefox with an empty profile of its own and print the answers
cd ~/Work/poweros; W=${1:-g5}; [ $W = g5 ] && G=tests/g5ssh || { export VM=$W; G=tests/vssh; }; [ "${2:-headless}" = headless ] && H=--headless || H="--new-window"
$G 'mkdir -p /tmp/kan && cat > /tmp/kan/kan.html' < tests/snelheid/kan.html
timeout ${MAX:-50} $G "export $ENVX H='$H' PREFS='$PREFS' DISPLAY=:0; bash -s" <<'V'
cd /tmp/kan; rm -rf p uit.txt; mkdir p; printf 'user_pref("browser.aboutwelcome.enabled",false);user_pref("datareporting.policy.dataSubmissionEnabled",false);user_pref("browser.shell.checkDefaultBrowser",false);%s\n' "$PREFS" > p/user.js
cat > s.py <<'P'
import http.server
class S(http.server.SimpleHTTPRequestHandler):
    def do_POST(s): open('/tmp/kan/uit.txt','wb').write(s.rfile.read(int(s.headers['Content-Length']))); s.send_response(204); s.end_headers()
    def log_message(s,*a): pass
http.server.HTTPServer(('127.0.0.1',8077),S).serve_forever()
P
python3 s.py & w=$!; sleep 1; ${FF:-/usr/bin/firefox} $H --no-remote --profile /tmp/kan/p http://127.0.0.1:8077/kan.html >ff.log 2>&1 & f=$!; for i in $(seq 90); do [ -s uit.txt ] && break; sleep .5; done; cat uit.txt || echo "no answer"; kill $f $w; grep -iE "webgl|egl|glx" ff.log | sort | uniq -c | head -5
V
