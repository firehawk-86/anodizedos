#!/bin/bash
# ffstart-g5.sh [SECONDS] [PROFILE FOLDER in /tmp/kan] [FIREFOX]: (on the G5) starts Firefox and shows when the window is there and, every 3 seconds, what it is busy with; closes it properly, so that its start-up cache is written
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/kan; P=${2:-pf-open}; FF=${3:-firefox}; s=$(date +%s%N)
$FF --no-remote --profile /tmp/kan/$P ${U:-about:blank} >ffstart.log 2>&1 & f=$!
(for i in $(seq 200); do sleep .05; [ -n "$(xdotool search --onlyvisible --class firefox 2>/dev/null)" ] && { echo "window after $(( ($(date +%s%N)-s)/1000000 )) ms"; break; }; done) &
top -H -b -d 3 -n $(( ${1:-36}/3+1 )) -w 200 | awk '/^top/{k++; if(k>2)print (k-1)*3" s: "l; l=""} k>1 && $1~/^[0-9]+$/ && $9>5{c=$12; for(i=13;i<=NF;i++)c=c"_"$i; l=l sprintf("%s %d%%, ",c,$9)} END{print (k)*3" s: "l}' | cut -c1-330
wmctrl -lp | awk -v p=$f '$3==p{print $1}' | xargs -r -n1 wmctrl -ic; for i in $(seq 60); do kill -0 $f 2>/dev/null || break; sleep .25; done; echo "closed after $((i/4)) s; $(grep LastVersion $P/compatibility.ini) $(ls $P/startupCache 2>/dev/null | xargs)"; kill $f 2>/dev/null; wait $f 2>/dev/null; tail -3 ffstart.log | cut -c1-200
