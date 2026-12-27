#!/bin/bash
# ffstartjs-g5.sh PROFILE [SECONDS] [FIREFOX]: (on the G5) Firefox's own profiler from the first moment; result /tmp/kan/ffstart.json (read it with tests/profiel153.py on the PC)
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/kan; rm -f ffstart.json; s=$(date +%s%N)
export MOZ_PROFILER_STARTUP=1 MOZ_PROFILER_STARTUP_FEATURES=js,cpu MOZ_PROFILER_STARTUP_FILTERS=GeckoMain MOZ_PROFILER_STARTUP_INTERVAL=4 MOZ_PROFILER_STARTUP_ENTRIES=8000000 MOZ_PROFILER_SHUTDOWN=/tmp/kan/ffstart.json
${3:-firefox} --no-remote --profile /tmp/kan/$1 about:blank >ffstart.log 2>&1 & f=$!
for i in $(seq 200); do sleep .05; [ -n "$(xdotool search --onlyvisible --class firefox 2>/dev/null)" ] && { echo "window after $(( ($(date +%s%N)-s)/1000000 )) ms (with profiler)"; break; }; done
sleep $(( ${2:-14}-7 )); wmctrl -lp | awk -v p=$f '$3==p{print $1}' | xargs -r -n1 wmctrl -ic; for i in $(seq 80); do kill -0 $f 2>/dev/null || break; sleep .25; done; kill $f 2>/dev/null; ls -la ffstart.json; zstd -q -3 -f ffstart.json
