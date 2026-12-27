#!/bin/bash
# rand.sh: right colours up to the edges? Opens tests/snelheid/rand.html on the G5, takes a screenshot and looks for pixels with another colour inside the one-colour boxes
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
timeout 9 tests/g5ssh 'cat > /tmp/kan/rand.html' < tests/snelheid/rand.html 9>&-
timeout 50 tests/g5ssh "cd /tmp/kan; export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; rm -f meetstart uit.txt; python3 sv.py 2>/dev/null & w=\$!; cd /tmp/kan; ${FF:-firefox} --kiosk --no-remote --profile /tmp/kan/warm 'http://127.0.0.1:8078/rand.html?$RANDOM' >ffp.log 2>&1 & f=\$!; trap 'kill \$f \$w; sleep 3; kill -9 \$f 2>/dev/null' EXIT; trap 'exit 1' HUP TERM PIPE; for i in \$(seq 70); do [ -e meetstart ] && break; sleep .5; done; import -window root -silent /tmp/kan/rand.png" 9>&-
timeout 15 tests/g5ssh 'cat /tmp/kan/rand.png' 9>&- > build/meting/rand.png; timeout 6 tests/g5ssh 'cat /tmp/kan/uit.txt' 9>&- > build/meting/rand.json; python3 -I tests/rand.py
