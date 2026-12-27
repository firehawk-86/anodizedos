#!/bin/bash
# reeks-g5.sh (runs on the G5, detached; FF=other firefox, WARM=other profile folder): series of Firefox measurements in /tmp/kan/reeks.txt; result in /tmp/kan/reeks.uit. Lines: name|page#hash|prefs (;-separated user_pref lines)|environment
export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 RADEON_DEBUG=nocmask; cd /tmp/kan; : > reeks.uit
python3 sv.py 2>/dev/null & w=$!; B='user_pref("media.autoplay.default",0);user_pref("browser.startup.page",0);user_pref("browser.sessionstore.resume_from_crash",false);user_pref("toolkit.startup.max_resumed_crashes",-1);user_pref("browser.safebrowsing.provider.google4.updateURL","");user_pref("browser.safebrowsing.provider.google.updateURL","");user_pref("browser.safebrowsing.provider.mozilla.updateURL","");user_pref("services.settings.server","data:,none");'
start() { echo "$B$1" > ${WARM:-warm}/user.js; env $3 ${FF:-/usr/bin/firefox} ${HEAD---kiosk} --no-remote --profile /tmp/kan/${WARM:-warm} "http://127.0.0.1:8078/$2" >ffv.log 2>&1 & f=$!; }
stop() { kill $f; for i in $(seq 20); do kill -0 $f 2>/dev/null || break; sleep .5; done; kill -9 $f 2>/dev/null; sleep 1; }
if [ ! -d ${WARM:-warm} ]; then sudo cp -a ${SKEL:-/etc/skel/.mozilla/firefox/poweros.default} ${WARM:-warm}; sudo chown -R power:power ${WARM:-warm}; start "" "leeg.html"; sleep 45; stop; fi
while IFS='|' read -r n p x e; do [ -n "$n" ] || continue; rm -f uit.txt meet.txt; start "$x" "$p" "$e"; for i in $(seq ${T:-90}); do [ -s uit.txt ] && break; sleep .5; done; sleep .5; { echo "## $n"; cat uit.txt meet.txt 2>/dev/null || echo "no answer"; } >> reeks.uit; stop; done < reeks.txt
kill $w; echo KLAAR >> reeks.uit
