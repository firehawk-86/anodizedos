#!/bin/bash
# inlogbeeld.sh VM LABEL [SHOTS]: how does the desktop build up after a login? Logs out when somebody is in, logs in with the test account and takes a picture about every second.
# Prints per picture: seconds since the password, the light of the middle of the screen (0 = black), and of the bar. About a minute.
cd "$(dirname "$0")/.."; export VU=$(cut -d: -f1 tests/testaccount) VM=$1; L=$2; N=${3:-28}; W=$(cut -d: -f2- tests/testaccount)
timeout 12 tests/vssh 'export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; pgrep -x xfce4-session >/dev/null && { xfconf-query -c xfce4-session -p /general/SaveOnExit -n -t bool -s false; xfce4-session-logout --logout --fast; }' >/dev/null 2>&1
for i in $(seq 25); do sleep 1; timeout 6 tests/vssh 'pgrep -x xfce4-session >/dev/null || { pgrep -f "lightdm-gtk-greete[r]" >/dev/null && exit 7; }' >/dev/null 2>&1; [ $? = 7 ] && break; done; sleep ${WACHT:-12}
mkdir -p tests/run/inlog; rm -f tests/run/inlog/$L-*.png; bash tests/typ.sh $VM "$W" ret >/dev/null 2>&1; s=$(date +%s%N)
for i in $(seq $N); do n=$(printf '%02d' $i); echo "$n $(( ($(date +%s%N) - s) / 1000000 ))"; podman exec $VM bash /work/tests/shot.sh inlog/$L-$n >/dev/null 2>&1; done > tests/run/inlog/$L.tijd
while read n t; do f=tests/run/inlog/$L-$n.png; [ -s $f ] || continue; echo "$t $(magick $f -crop 50%x40%+0+15% +repage -crop 300x300+100+120 +repage -colorspace gray -format '%[fx:round(mean*100)]' info:) $(magick $f -crop 200x20+400+2 +repage -colorspace gray -format '%[fx:round(mean*100)]' info:)"; done < tests/run/inlog/$L.tijd | awk -v l=$L 'BEGIN{print "== " l " (seconds, middle, bar)"} {printf "%.1f:%s/%s  ", $1/1000, $2, $3} END{print ""}'
