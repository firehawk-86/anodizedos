#!/bin/bash
# nieuwe-gebruiker-g5.sh [SECONDS]: (on the G5) start Firefox as a brand new user would (home in /tmp/kan/huis = a copy of our skel) and show every 5 s which threads work
export HOME=/tmp/kan/huis DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 RADEON_DEBUG=nocmask; s=$(date +%s%N); T() { echo $(( ($(date +%s%N)-s)/1000000 )); }
stop() { kill $f 2>/dev/null; for i in $(seq 16); do kill -0 $f 2>/dev/null || return; sleep .5; done; kill -9 $f; }; trap stop EXIT; trap "exit 1" HUP TERM PIPE; pgrep -x firefox >/dev/null && { echo "another Firefox is running"; exit 1; }
/usr/bin/firefox --no-remote file:///tmp/snelheid/leeg.html > /tmp/kan/ng.log 2>&1 & f=$!; for i in $(seq 100); do xdotool search --onlyvisible --class firefox >/dev/null 2>&1 && break; sleep .2; done; echo "window after $(T) ms"
snap() { for p in $(pgrep -f '[f]irefox'); do for t in /proc/$p/task/*/stat; do sed -E 's/^([0-9]+) \((.*)\) . (.*)$/\1|\2|\3/' $t 2>/dev/null; done; done | awk -F'|' '{split($3,a," "); print $1"|"$2"|"a[11]+a[12]}'; }
snap > /tmp/kan/a; for i in $(seq $(( ${1:-25}/5 ))); do sleep 5; snap > /tmp/kan/b; echo "$(T) ms: $(awk -F'|' 'NR==FNR{o[$1]=$3;next}{d=$3-o[$1];if(d>14)print d/5"% "$2}' /tmp/kan/a /tmp/kan/b | sort -rn | head -6 | tr '\n' ',')"; mv /tmp/kan/b /tmp/kan/a; done
stop; for i in $(seq 0); do kill -0 $f 2>/dev/null || break; sleep .5; done; ls -la $HOME/.cache/mozilla/firefox/*/safebrowsing/google4 | head -12
