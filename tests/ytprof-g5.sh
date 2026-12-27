#!/bin/bash
# ytprof-g5.sh URL (runs on the G5): the whole machine under the profiler while a YouTube page loads (yt-laad.data) and while it plays (yt-speel.data)
cd /tmp/kan; Q=/tmp/kan/perf; R="sudo env LD_LIBRARY_PATH=$Q/usr/lib/powerpc64-linux-gnu $Q/usr/bin/perf record -a -F 499 -e cycles"
python3 ytkijk-g5.py "$1" ${3:-56} ${4:-8} & k=$!; trap 'kill $k 2>/dev/null; wait $k' EXIT; trap "exit 1" HUP TERM PIPE
sleep ${L:-8}; $R -o yt-laad.data sleep 12 2>&1 | tail -1; sleep ${S:-20}; $R -o yt-speel.data sleep ${D2:-10} 2>&1 | tail -1; sudo sh -c 'cat /proc/kallsyms > kallsyms; chown power yt-*.data kallsyms'; wait $k
