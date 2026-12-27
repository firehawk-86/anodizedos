#!/bin/bash
# klikvenster-g5.sh [DISPLAY]: (on the G5) ms from starting a program to its window on the screen, second start (files are in memory); closes what it opened
export DISPLAY=${1:-:0} LC_ALL=C; t() { local n=$1 k=$2; shift 2; wmctrl -lx | awk '{print $1}' | sort > /tmp/kv.a; local a=$(date +%s%N) w=; (setsid "$@" >/dev/null 2>&1 &)
for i in $(seq 160); do w=$(wmctrl -lx 2>/dev/null | grep -i "$k" | awk '{print $1}' | sort | comm -13 /tmp/kv.a - | head -1); [ -n "$w" ] && break; sleep .02; done; printf '%-10s %s ms\n' $n $((($(date +%s%N)-a)/1000000)); sleep 1; [ -z "$w" ] || wmctrl -ic $w; sleep .7; }
for r in 1 2; do t files thunar thunar /usr/share/applications; t editor mousepad mousepad; t terminal xfce4-terminal xfce4-terminal; t settings settings xfce4-settings-manager; t programs anodizedos anodizedos-programmas; t pdf atril atril; t taskman terminal xfce4-terminal -x btop; done
