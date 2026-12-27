#!/bin/bash
# ffvenster-g5.sh ROUNDS PROFILE[=FIREFOX]...: (on the G5) only the time until Firefox's window is there, for several profiles or builds in turns; every start is closed properly
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/kan; R=$1; shift; declare -A T
for r in $(seq $R); do for x in "$@"; do P=${x%%=*}; F=firefox; [[ $x == *=* ]] && F=${x#*=}; s=$(date +%s%N); $F --no-remote --profile /tmp/kan/$P about:blank >/dev/null 2>&1 & f=$!; w=
for i in $(seq 300); do sleep .03; [ -n "$(xdotool search --onlyvisible --class firefox 2>/dev/null)" ] && { w=$(( ($(date +%s%N)-s)/1000000 )); break; }; done; T[$x]+=" $w"; sleep ${NA:-2.5}
wmctrl -lp | awk -v p=$f '$3==p{print $1}' | xargs -r -n1 wmctrl -ic; for i in $(seq 40); do kill -0 $f 2>/dev/null || break; sleep .2; done; kill $f 2>/dev/null; sleep .5; done; done
for x in "$@"; do echo "$x: window after${T[$x]} ms"; done
