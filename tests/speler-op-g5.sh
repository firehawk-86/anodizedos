#!/bin/bash
# speler-op-g5.sh SCRIPT [ARGS]: run a test script on the G5 inside the shared lock (build/g5.lock, so that measurements do not disturb each other); at most MAX seconds (default 60), waits WAIT seconds for its turn (default 280).
# The script is copied to /tmp/spelers (RAM) first and gets no keyboard, otherwise ffmpeg and mpv eat the rest of it.
# While build/speler/pauze exists nothing starts, also when the turn comes later: somebody is using the G5.
cd "$(dirname "$0")/.."; S=$1; shift; A=$(printf "%q " "$@"); N=$(basename $S); P=build/speler/pauze; [ -e $P ] && { echo "pause: $(cat $P)"; exit 3; }
exec 9>build/g5.lock; flock -w ${WAIT:-280} 9 || { echo "no turn"; exit 1; }; [ -e $P ] && { echo "pause: $(cat $P)"; exit 3; }
timeout 8 tests/g5ssh "mkdir -p /tmp/spelers; cat > /tmp/spelers/$N" < $S 9>&-; timeout ${MAX:-60} tests/g5ssh "cd /tmp/spelers; echo \"load \$(cut -d' ' -f1-3 /proc/loadavg)\"; bash /tmp/spelers/$N $A < /dev/null" 9>&-
