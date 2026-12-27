#!/bin/bash
# rest-bureau.sh [NAME] (runs on the G5): mouse over the dock, dragging a window of its own, idle desktop; per part the smoothness and which programs used the processor
export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus; B=/tmp/rest/bm
tikken() { for p in /proc/[0-9]*; do { read -r s < $p/stat; } 2>/dev/null || continue; n=${s#*(}; n=${n%)*}; set -- ${s##*) }; echo "${p#/proc/} ${n// /_} $((${12}+${13}))"; done 2>/dev/null | LC_ALL=C sort; }
deel() { local s=$1; shift; tikken > /tmp/rest/a; "$@"; tikken > /tmp/rest/b; LC_ALL=C join /tmp/rest/a /tmp/rest/b | awk -v s=$s '{d=($5-$3)/s; if (d>=1) printf "%s %d%%\n", $2, d}' | sort -k2 -nr | head -8 | tr '\n' ',' | sed 's/,$/\n/; s/,/, /g; s/^/   processor: /'; }
D=$(sleep .3; xdotool search --class plank 2>/dev/null | while read w; do eval $(xdotool getwindowgeometry --shell $w); [ $WIDTH -gt 100 ] && echo "$w $X $Y $WIDTH $HEIGHT"; done | sort -k4 -nr | head -1); set -- $D; DW=$1; X0=$(($2+$4/2-280)); X1=$(($2+$4/2+280)); Y=$(($3+$5-35)); echo "dock window $D, line $X0-$X1 at $Y"
P=${PARTS:-hover drag still}
[[ $P == *hover* ]] && for i in 1 2; do deel 6 $B hover $X0 $Y $X1 $Y 6 $DW; done
if [[ $P == *drag* ]]; then xfce4-terminal --disable-server --title=resttest --geometry=90x24 --hide-menubar >/dev/null 2>&1 & t=$!; for i in $(seq 40); do W=$(xdotool search --onlyvisible --name '^resttest$' 2>/dev/null | tail -1); [ -n "$W" ] && break; sleep .25; done; sleep 1.5; xdotool windowmove $W 300 200; sleep .8; import -window root -silent /tmp/rest/drag.png; X=$(xwininfo -id $W | awk '/Absolute.*X:/{print $NF}'); Y=$(xwininfo -id $W | awk '/Absolute.*Y:/{print $NF}'); WIDTH=$(xwininfo -id $W | awk '/Width:/{print $NF}')
 for i in 1 2; do deel 6 $B drag $((X+WIDTH/2)) $((Y-14)) $((X+WIDTH/2+600)) $((Y+250)) 6 $W; done; kill $t; fi
[[ $P == *still* ]] && deel 10 $B still 10
xdotool mousemove 960 560
