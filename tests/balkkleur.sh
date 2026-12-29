#!/bin/bash
# balkkleur.sh (VM=, VU= like tests/vssh; somebody is logged in on the test Mac, colours of the css already in the theme): the three stands of the bar must look different from each other, in light and in dark.
# Double click for the next stand, then how much of the wallpaper still shows through an empty stretch of the bar (spread of the brightness, 0 = one flat colour). Pictures: tests/run/kleur-MODE-STAND.png, with a message window next to it.
cd "$(dirname "$0")/.."; timeout ${T:-170} tests/vssh 'cat > /tmp/bkl.sh; bash /tmp/bkl.sh' <<'Z'
export LC_ALL=C.UTF-8 DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; f=0; mkdir -p /tmp/kleur
S=$HOME/.config/anodizedos/balk; W=$(xdotool getdisplaygeometry | cut -d" " -f1); X=$((W * 33 / 100)); nu() { cat $S 2>/dev/null || echo half; }
for m in licht donker; do
  [ "$(cat $HOME/.config/anodizedos/uiterlijk 2>/dev/null)" = $m ] || { anodizedos-uiterlijk $m; sleep 9; }
  for i in 1 2 3; do [ "$(nu)" = half ] && break; xdotool mousemove $X 12 click --repeat 2 --delay 120 1; sleep 2; done
  for s in half vast doorzichtig; do
    [ "$(nu)" = $s ] || { echo "FAIL $m: the bar stands at $(nu), not at $s"; f=1; }
    (setsid notify-send -t 4000 -a AnodizedOS "The bar: $s" "A message to read on this background." >/dev/null 2>&1 &); xdotool mousemove 600 400; sleep 2.5; import -window root /tmp/kleur/$m-$s.png
    echo "$m $s $(convert /tmp/kleur/$m-$s.png -crop $((W / 12))x18+$((X - W / 24))+3 +repage -colorspace Gray -format '%[fx:round(1000*standard_deviation)] %[fx:round(100*mean)]' info:)"; sleep 3
    xdotool mousemove $X 12 click --repeat 2 --delay 120 1; sleep 2
  done
done > /tmp/kleur/uit; cat /tmp/kleur/uit
awk '$1 != "FAIL" {s[$1, $2] = $3; g[$1, $2] = $4} END {for (i = 1; i < 3; i++) {m = i == 1 ? "licht" : "donker"; a = s[m, "vast"]; b = s[m, "half"]; c = s[m, "doorzichtig"]; ok = a < b && b < c && b >= c * .2; print (ok ? "ok  " : "FAIL"), m ": spread solid", a, "half", b, "transparent", c; if (!ok) f = 1} exit f}' /tmp/kleur/uit || f=1
[ $f = 0 ] && echo "good bar: three stands that look different"; exit $f
Z
r=$?; for n in licht-half licht-vast licht-doorzichtig donker-half donker-vast donker-doorzichtig; do timeout 15 tests/vssh "cat /tmp/kleur/$n.png" > tests/run/kleur-$n.png; done; exit $r
