#!/bin/bash
# echt-g5.sh [ID]: (on the G5) ONE film straight from YouTube, one lookup. Starts behind the locked screen; only when YouTube gives the film does the lock go off, then 45 s in the window and 12 s full screen are measured, and the screen is locked again.
cd ~/proef/cathode/meet; P=$(pgrep -u $UID -x xfce4-session | head -1); [ -n "$P" ] || { echo "nobody is logged in on the screen"; exit 1; }
. <(sed -n '/^while IFS/,/^film()/p' ../meet-g5.sh | grep -v -e GetActive -e '^film()'); unset CATHODE_HULP CATHODE_FILM
xfce4-screensaver-command --query | grep -q "is active" && slot=1 || slot=0; echo "locked before: $slot"; [ $slot = 1 ] || { echo "the screen is in use: not now"; exit 2; }
begin 720; t=$(ms); cathode "https://youtu.be/${1:-WhWc3b3KhnY}"; for i in $(seq 250); do grep -qE '"fout"|stap 3' uit.txt && break; sleep .1; done
if ! grep -q "stap 3" uit.txt; then echo "does not play: $(grep -oE '"fout": "[a-z]*"' uit.txt | tail -1)"; wmctrl -ic $W; sleep 1.5; pgrep -x "cathode|mpv" || echo closed; exit 3; fi
for n in 1 2 3; do echo "step $n after $(($(awk -v n=$n '$2 == "stap" && $3 == n { print $1; exit }' uit.txt)-t)) ms"; done
xfce4-screensaver-command --deactivate; trap 'xfce4-screensaver-command --lock' EXIT; sleep 3; a=$(laatste 'request_id.:7' 'data.:[0-9.]*'); s=$(ms)
last "YouTube, window" 45; foto echt-venster; echo "film went from $a to $(laatste 'request_id.:7' 'data.:[0-9.]*') in $((($(ms)-s)/1000)) s; stops to load: $(grep -c 'paused-for-cache.*true' uit.txt)"
toets f; sleep 4; last "YouTube, full screen" 12; foto echt-vol; toets Escape; sleep 1; grep -oE '"hoogte": [0-9]+' uit.txt | tail -1; sluit; pgrep -x "cathode|mpv" || echo closed
