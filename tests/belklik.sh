#!/bin/bash
# belklik.sh (VM=, VU= like tests/vssh; somebody is logged in on the test Mac): a click on a message in the list of the bell opens the program that sent it. Sends one message at a time, opens the list, clicks the newest.
cd "$(dirname "$0")/.."; timeout ${T:-110} tests/vssh 'cat > /tmp/bk.sh; bash /tmp/bk.sh' <<'Z'
export LC_ALL=C.UTF-8 DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; f=0
p() {   # NAME PROGRAM(pattern of the command line) notify-send arguments...
  n=$1 w=$2; shift 2; pkill -f "$w"; (setsid notify-send "$@" >/dev/null 2>&1 &); sleep 2.5
  b=$(for i in $(xdotool search --class wrapper); do eval $(xdotool getwindowgeometry --shell $i); r=$(tr '\0' ' ' < /proc/$(xdotool getwindowpid $i 2>/dev/null)/cmdline 2>/dev/null); case $r in *libnotification-plugin*) [ $Y = 0 ] && echo $((X + WIDTH / 2)) ;; esac; done | head -1)
  [ -n "$b" ] || { echo "FAIL no bell in the bar"; f=1; return; }
  xdotool mousemove $b 12 click 1; sleep 2.5; xdotool mousemove $((b - 120)) 100; sleep .6; xdotool click 1; for i in $(seq 24); do pgrep -f "$w" >/dev/null && break; sleep .5; done
  if pgrep -f "$w" >/dev/null; then echo "ok   $n: opens"; else echo "FAIL $n: nothing opened"; xdotool key Escape; f=1; fi; sleep 1; pkill -f "$w"; sleep .5
}
b=0; for i in 1 2; do xdotool mousemove 5 300; pkill -x xfce4-notifyd-c; done   # nothing in front
p "warm up (the first list takes long)" "bin/anodizedos-programma[s] updates" -a AnodizedOS -h string:desktop-entry:anodizedos-updates "Updates" "warm up" >/dev/null; f=0; xdotool key Escape; sleep 1
p "updates, as sent since 27" "bin/anodizedos-programma[s] updates" -a AnodizedOS -h string:desktop-entry:anodizedos-updates "Updates" "2 updates are ready."
p "updates, as sent by 26" "bin/anodizedos-programma[s] updates" -a AnodizedOS -A show=Show "Updates" "2 updates are ready."
p "the team" "bin/anodizedos-uiterlijk-venste[r]" -a AnodizedOS -h string:desktop-entry:anodizedos-uiterlijk "Meet your team" "They go with your processor and graphics card, and are in the terminal and in About This Mac. Also as your wallpaper?"
p "a program by its name" "mousepa[d]" -a Mousepad "Mousepad" "A message from a program that only gives its name."
[ $f = 0 ] && echo "good bell: a click opens the program"; exit $f
Z
