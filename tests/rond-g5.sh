#!/bin/bash
# rond-g5.sh PAGE (runs on the G5): one page in Firefox with a fresh test profile, prints its answer and the work of each thread
cd /tmp/kan; export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; [ -e warm/prefs.js ] || { sudo cp -a /etc/skel/.mozilla/firefox/poweros.default warm && sudo chown -R $(id -u):$(id -g) warm; }
echo 'user_pref("media.autoplay.default",0);user_pref("browser.startup.page",0);user_pref("browser.sessionstore.resume_from_crash",false);user_pref("toolkit.startup.max_resumed_crashes",-1);' > warm/user.js; [ -n "$PREFS" ] && echo "$PREFS" >> warm/user.js
rm -f uit.txt meet.txt meetstart; python3 sv.py 2>/dev/null & w=$!; ${FF:-/usr/bin/firefox} --kiosk --no-remote --profile /tmp/kan/warm "http://127.0.0.1:8078/$1" >ffp.log 2>&1 & f=$!
trap 'kill $f $w 2>/dev/null; for i in $(seq 14); do kill -0 $f 2>/dev/null || exit; sleep .5; done; kill -9 $f' EXIT; trap "exit 1" HUP TERM PIPE
for i in $(seq ${T:-104}); do [ -s uit.txt ] && break; sleep .5; done; cat uit.txt meet.txt
