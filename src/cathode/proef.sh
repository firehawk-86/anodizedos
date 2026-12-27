#!/bin/bash
# proef.sh DISPLAY Light|Dark nl|en STEP...: (in the container pwr-cathode) Cathode in an invisible X server with our theme; pictures in build/cathode/beeld. Steps: "foto NAME", "wacht S", "klik X Y", "toets KEY", "typ TEXT", "beweeg X Y", "sh COMMAND"
# Several can run at the same time, each with its own display number.
D=$1; M=$2; T=$3; shift 3; H=/tmp/h$D; m=${M,,}; UIT=/work/build/cathode/beeld; mkdir -p $UIT; [ -n "$HOUD" ] || rm -rf $H; mkdir -p $H/.config/gtk-3.0 $H/.themes $H/.icons
for t in /work/build/themeout/themes/*; do ln -sfn $t $H/.themes/; done; for t in /work/build/themeout/icons/*; do ln -sfn $t $H/.icons/; done
printf "[Settings]\ngtk-theme-name=WhiteSur-$M\ngtk-icon-theme-name=AnodizedOS-$m\ngtk-font-name=Inter 10\ngtk-application-prefer-dark-theme=$([ $M = Dark ] && echo 1 || echo 0)\n" > $H/.config/gtk-3.0/settings.ini
export HOME=$H DISPLAY=:$D LANG=$([ $T = nl ] && echo nl_NL.UTF-8 || echo en_US.UTF-8) XDG_CONFIG_HOME=$H/.config XDG_DATA_HOME=$H/.local/share XDG_CACHE_HOME=$H/.cache CATHODE_HULP=${CATHODE_HULP-/work/src/cathode/cathode-zoek} NO_AT_BRIDGE=1
mkdir -p $H/.config/mpv; [ -n "$MPVCONF" ] || printf 'vo=x11\nao=null\nsws-scaler=fast-bilinear\n' > $H/.config/mpv/mpv.conf
Xvfb :$D -screen 0 ${MAAT:-1280x800}x24 >/dev/null 2>&1 & X=$!; for i in $(seq 50); do xdpyinfo >/dev/null 2>&1 && break; sleep .1; done
eval $(dbus-launch --sh-syntax); xfwm4 --compositor=off >/dev/null 2>&1 & W=$!; sleep .7
${PROG:-/work/build/cathode/cathode-pc} $OPEN > $H/uit.txt 2>&1 & P=$!; sleep ${BEGIN:-2}
for s in "$@"; do set -- $s
    case $1 in foto) import -window root $UIT/$2.png ;; wacht) sleep $2 ;; klik) xdotool mousemove $2 $3 click ${4:-1} ;; dubbel) xdotool mousemove $2 $3 click --repeat 2 --delay 90 1 ;; toets) xdotool key $2 ;; typ) shift; xdotool type --delay 15 "$*" ;; beweeg) xdotool mousemove $2 $3 ;; sh) shift; eval "$*" ;; esac; done
kill -0 $P 2>/dev/null && echo "display $D: runs" || { wait $P; echo "display $D: GONE, exit $?"; }; [ -n "$BLIJF" ] || { xdotool key ctrl+w; sleep 1; kill -0 $P 2>/dev/null && echo "display $D: did not close"; }
grep -v -E "dconf|Theme parsing|at-spi" $H/uit.txt | sort | uniq -c | sort -rn | head -12; kill $P $W $X $DBUS_SESSION_BUS_PID 2>/dev/null; pgrep -fa "h$D/|cathode-zoek" | head -3; exit 0
