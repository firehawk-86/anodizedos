#!/bin/bash
# speler-mpvdec.sh "LIBDIRS" "THREADS" "FILES" [ROUNDS] (runs on the G5, use speler-op-g5.sh): how fast mpv itself unpacks a film with our settings, no window, no sound, as fast as it can
for l in $1; do n=$(LD_LIBRARY_PATH=$l ldd /usr/bin/mpv | grep -c "=> $l/"); [ $n -ge 4 ] || { echo "STOP: mpv does not take its libraries from $l ($n of 4)"; exit 1; }; done; cd /tmp/spelers; export TIMEFORMAT='%R wall %U user'
for f in $3; do for r in $(seq ${4:-2}); do for l in $1; do for t in $2; do n=$( { time LD_LIBRARY_PATH=$l /usr/bin/mpv --no-config --include=/etc/mpv/mpv.conf --vo=null --untimed --no-audio --no-terminal --vd-lavc-threads=$t $f </dev/null >/dev/null 2>&1 || echo FAILED >&2; } 2>&1 ); echo "$f $(basename $l) $t threads: $n"; done; done; done; done
