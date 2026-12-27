#!/bin/bash
# kijk-g5.sh URL SECONDS...: open a page in the test profile on the G5, touch nothing, and take a screenshot after each number of seconds (build/meting/kijk-N.png)
cd "$(dirname "$0")/.."; U=$1; shift; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
timeout 100 tests/g5ssh "cd /tmp/kan; export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; rm -f kijk-*.png; firefox --no-remote --profile /tmp/kan/warm '$U' >ffp.log 2>&1 & f=\$!; cd /tmp/kan; trap 'kill \$f; sleep 3; kill -9 \$f 2>/dev/null' EXIT; trap 'exit 1' HUP TERM PIPE; s=\$SECONDS; for n in $*; do while [ \$((SECONDS-s)) -lt \$n ]; do sleep .5; done; import -window root -silent -resize 50% kijk-\$n.png; echo \"\$n s: \$(xdotool search --onlyvisible --class firefox getwindowname 2>/dev/null | head -1)\"; done" 9>&-
timeout 20 tests/g5ssh 'cd /tmp/kan; tar cf - kijk-*.png' 9>&- | tar xf - -C build/meting; ls build/meting/kijk-*
