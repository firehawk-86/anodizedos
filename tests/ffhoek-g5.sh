#!/bin/bash
# ffhoek-g5.sh PROFILE[=FIREFOX]...: (on the G5) colour of the lower corners of a Firefox window that is not maximised, after a few new pictures; blue = the corners are not cleared (src/patch_hoeken.py)
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/kan
for x in "$@"; do P=${x%%=*}; F=firefox; [[ $x == *=* ]] && F=${x#*=}; $F --no-remote --profile /tmp/kan/$P 'data:text/html,<body bgcolor=222222><h1>hoeken' >/dev/null 2>&1 & f=$!; sleep 8
w=$(xdotool search --onlyvisible --class firefox | tail -1); wmctrl -ir $w -b remove,maximized_vert,maximized_horz; sleep .5; wmctrl -ir $w -e 0,300,200,900,600; sleep 1.5; xdotool mousemove 700 760; for i in 1 2 3; do xdotool key --window $w ctrl+t; sleep .7; done; sleep .8
xwd -root -silent 2>/dev/null > /tmp/kan/hoek-$P.xwd || import -window root /tmp/kan/hoek-$P.png; [ -s /tmp/kan/hoek-$P.xwd ] && convert xwd:/tmp/kan/hoek-$P.xwd /tmp/kan/hoek-$P.png; xwininfo -id $w | grep -E "Absolute|Width|Height" | xargs
wmctrl -lp | awk -v p=$f '$3==p{print $1}' | xargs -r -n1 wmctrl -ic; sleep 1.5; kill $f 2>/dev/null; wait $f 2>/dev/null; done
