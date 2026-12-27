#!/bin/bash
# vidfoto.sh PAGE#HASH NAME: screenshot of the G5 while Firefox plays the page's video, to build/meting/NAME.png
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
timeout 9 tests/g5ssh 'cat > /tmp/kan/vid.html' < tests/snelheid/vid.html 9>&-
timeout 50 tests/g5ssh "cd /tmp/kan; export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; rm -f meetstart; python3 sv.py 2>/dev/null & w=\$!; cd /tmp/kan; firefox --kiosk --no-remote --profile /tmp/kan/warm 'http://127.0.0.1:8078/$1' >ffp.log 2>&1 & f=\$!; trap 'kill \$f \$w; sleep 3; kill -9 \$f 2>/dev/null' EXIT; trap 'exit 1' HUP TERM PIPE; for i in \$(seq 70); do [ -e meetstart ] && break; sleep .5; done; import -window root -silent /tmp/kan/vidfoto.png" 9>&-
timeout 15 tests/g5ssh 'cat /tmp/kan/vidfoto.png' 9>&- > build/meting/$2.png; ls -la build/meting/$2.png
