#!/bin/bash
# speler-meet.sh mpv|vlc FILE SECONDS [options] (runs on the G5, use speler-op-g5.sh): plays FILE full screen, prints shown/dropped pictures and processor time per thread over the middle part.
# VB=1 waits for the picture of the screen (vsync), VB=0 does not. LIBS=folder takes other video libraries. CONF=file another mpv.conf.
W=$1 F=$2 T=$3; shift 3; export vblank_mode=${VB:-0} DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; cd /tmp/spelers; L=/tmp/spelers/log-$W.txt; rm -f $L
t() { for f in /proc/$1/task/*/stat; do sed 's/^\([0-9]*\) (\(.*\)) \(.*\)$/\1|\2|\3/' $f 2>/dev/null; done | awk -F'|' '{split($3,a," "); gsub(/ /,"_",$2); print $1,$2,a[12]+a[13]}' | sort -k1,1; }
x() { cut -d')' -f2- /proc/$(pgrep -x $1 | head -1)/stat | awk '{print $12+$13}'; }; s() { awk '/^cpu /{print $2+$3+$4+$6+$7+$8, $5}' /proc/stat; }
[ -n "$LIBS" ] && export LD_LIBRARY_PATH=$LIBS; echo "== $W $F vblank_mode=$vblank_mode $(basename "${LIBS:-system}") $*"
if [ $W = mpv ]; then /usr/bin/env ${LIBS:+LD_LIBRARY_PATH=$LIBS} $([ -n "$LIBS" ] && echo /usr/bin/mpv || echo /usr/local/bin/mpv) --no-config --include=${CONF:-/etc/mpv/mpv.conf} --fs --length=$T --no-terminal --log-file=$L --script=/tmp/spelers/tel.lua "$@" $F >/dev/null 2>&1 </dev/null & p=$!
else V=/usr/local/bin/vlc; [ -n "$LIBS" ] && { sed "s#/usr/lib/poweros-video#$LIBS#" $V > vlc-ander; V='sh vlc-ander'; }; $V -I rc --rc-fake-tty --fullscreen --no-video-title-show --play-and-exit -vv "$@" $F > $L 2>&1 < <(sleep $((T-1)); echo stats; sleep 1; echo quit; sleep 2) & p=$!; fi
sleep 3; t $p > t0; x0=$(x Xorg) w0=$(x xfwm4) s0=$(s); D=$((T-6)); sleep $D; t $p > t1; x1=$(x Xorg) w1=$(x xfwm4) s1=$(s)
join t0 t1 | awk -v d=$D '{u=($5-$3)/d; if(u>=1.5) printf "%s %.0f%%, ",$2,u}'; echo "Xorg $(( (x1-x0)/D ))%, xfwm4 $(( (w1-w0)/D ))%; whole machine $(echo $s0 $s1 | awk '{printf "%.0f%% of 200%%", 200*($3-$1)/(($3-$1)+($4-$2))}')"
for i in $(seq 32); do kill -0 $p 2>/dev/null || break; sleep .25; done; kill -0 $p 2>/dev/null && { echo "still running after the end, stopped"; kill $p; sleep 1; kill -9 $p 2>/dev/null; }
if [ $W = mpv ]; then grep -h "TEL" $L | tail -1 | grep -o "time .*" | cut -c1-300; else echo "$(grep -aE 'video decoded|frames displayed|frames lost|buffers lost' $L | tr -d '|' | tr -s ' ' | paste -sd,), too late: $(grep -c 'picture is too late' $L), decoder skipped: $(grep -c 'too late to be decoded\|late video' $L)"; grep -E "using video output|using vout display" $L | tail -2 | cut -c1-140; fi
