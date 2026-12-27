#!/bin/bash
# speler-libmd5.sh "LIBDIRS" "FILES" (runs on the G5, use speler-op-g5.sh): one checksum over all pictures as mpv gets them from the shared libraries; the same number for every folder = pixel for pixel the same
for l in $1; do n=$(LD_LIBRARY_PATH=$l ldd /usr/bin/mpv | grep -c "=> $l/"); [ $n -ge 4 ] || { echo "STOP: mpv does not take its libraries from $l ($n of 4)"; exit 1; }; done; cd /tmp/spelers
for f in $2; do for l in $1; do for t in ${T:-4}; do rm -f md.txt; LD_LIBRARY_PATH=$l /usr/bin/mpv --no-config --no-terminal --no-audio --vd-lavc-threads=$t --o=md.txt --of=framemd5 --ovc=rawvideo $f </dev/null >/dev/null 2>&1; echo "$f $(basename $l) $(grep -v '^#' md.txt | md5sum | cut -c1-32) $(grep -vc '^#' md.txt) pictures"; done; done; done
