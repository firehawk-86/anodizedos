#!/bin/bash
# test.sh (in a throw-away container of poweros-build with firefox-esr, xvfb, xdotool, imagemagick): the button "play in mpv" on a page with a film; f.webm = any film of 2 minutes in tests/run/knop
cd /tmp; F=/usr/lib/firefox-esr; cp /work/overlay/usr/lib/firefox/anode.cfg $F/; sed -i 's#|(www\\\.)?dailymotion#|film\\.test\\/video\\/&#' $F/anode.cfg; cp /work/overlay/usr/lib/firefox/defaults/pref/anode.js $F/defaults/pref/
grep -q film.test /etc/hosts || echo "127.0.0.1 film.test" >> /etc/hosts
printf '#!/bin/sh\necho "$(date +%%T) $@" >> /tmp/mpv-calls\n' > /usr/local/bin/anodizedos-film; chmod +x /usr/local/bin/anodizedos-film; : > /tmp/mpv-calls
mkdir -p web p; cp /work/tests/run/knop/f.webm web/; echo '<title>film</title><video id=v muted autoplay width=300 height=200 src=/f.webm></video><script>v.onloadedmetadata=()=>{v.currentTime=40};v.onpause=()=>{document.title="PAUSED"}</script>' > web/index.html
cat > web.py <<'P'
import http.server
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s): w=s.path.endswith('webm'); b=open('/tmp/web/'+('f.webm' if w else 'index.html'),'rb').read(); r=s.headers.get('Range'); a=int(r[6:].split('-')[0]) if r else 0; s.send_response(206 if r else 200); s.send_header('Content-Type','video/webm' if w else 'text/html'); s.send_header('Accept-Ranges','bytes'); r and s.send_header('Content-Range','bytes %d-%d/%d'%(a,len(b)-1,len(b))); s.send_header('Content-Length',str(len(b)-a)); s.end_headers(); b=b[a:]; s.wfile.write(b)
    def log_message(s,*a): pass
http.server.HTTPServer(('127.0.0.1',80),H).serve_forever()
P
pkill -f web.py; pkill Xvfb; pkill firefox; sleep .5; (python3 web.py &) ; (Xvfb :5 -screen 0 1100x600x24 >/dev/null 2>&1 &); sleep 1
echo 'user_pref("browser.startup.page",1);user_pref("browser.startup.homepage","http://film.test/video/123");user_pref("browser.aboutwelcome.enabled",false);user_pref("datareporting.policy.dataSubmissionEnabled",false);user_pref("dom.security.https_first",false);user_pref("browser.shell.checkDefaultBrowser",false);user_pref("security.sandbox.content.level",0);user_pref("termsofuse.bypassNotification",true);user_pref("devtools.console.stdout.chrome",true);user_pref("media.navigator.enabled",false);' > p/user.js
export DISPLAY=:5 HOME=/tmp MOZ_DISABLE_CONTENT_SANDBOX=1; (firefox-esr --no-remote --profile /tmp/p http://film.test/video/123 > ff.log 2>&1 &); sleep ${1:-9}; import -window root een.png
