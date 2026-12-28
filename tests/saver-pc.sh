#!/bin/bash
# saver-pc.sh: (in pwr-proef) every screensaver for some seconds in an invisible screen of the G5's size; pictures in tests/run and the processor time each one took
[ -d /work/src ] || { echo "only in the container: podman exec pwr-proef bash /work/$0"; exit 1; }
pkill Xvfb; sleep .2; Xvfb :6 -screen 0 1920x1200x24 >/dev/null 2>&1 & sleep .8; export DISPLAY=:6 LANG=en_US.UTF-8; cd /work; cp overlay/usr/share/anodizedos/logo.txt /tmp/logo.txt
gcc -O2 -Wall -Wno-misleading-indentation -o /tmp/saver src/saver/saver.c $(pkg-config --cflags --libs cairo-xlib pangocairo x11 xext) -lm || exit 1; cd /tmp
for m in ${@:-glans plaat tekst klok}; do SAVER_ZAAD=7 ./saver $m & p=$!; sleep 3; import -window root /work/tests/run/sv-$m-1.png; sleep 4; import -window root /work/tests/run/sv-$m-2.png; echo "$m: $(ps -o cputimes=,etimes= $p) s cpu/time, $(awk '{print $14+$15}' /proc/$p/stat) ticks"; kill $p; wait $p 2>/dev/null; done
