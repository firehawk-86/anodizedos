#!/bin/bash
# ffstartprof-g5.sh PROFILE [SECONDS] [FIREFOX]: (on the G5) the whole machine under the profiler while Firefox starts; result /tmp/kan/ffstart.data, busiest programs and libraries printed
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/kan; Q=/tmp/kan/perf; PF="env LD_LIBRARY_PATH=$Q/usr/lib/powerpc64-linux-gnu $Q/usr/bin/perf"
sudo $PF record -a -F 499 -e cycles -o ffstart.data sleep ${2:-9} >/dev/null 2>&1 & r=$!; sleep .4
${3:-firefox} --no-remote --profile /tmp/kan/$1 about:blank >/dev/null 2>&1 & f=$!; wait $r; sudo chown power ffstart.data; sudo cat /proc/kallsyms > kallsyms
wmctrl -lp | awk -v p=$f '$3==p{print $1}' | xargs -r -n1 wmctrl -ic; for i in $(seq 40); do kill -0 $f 2>/dev/null || break; sleep .25; done; kill $f 2>/dev/null
$PF script -i ffstart.data --kallsyms kallsyms -F comm,pid,ip,sym,symoff,dso 2>/dev/null | zstd -q -3 > ffstart.script.zst; $PF report -i ffstart.data --kallsyms kallsyms --sort comm,dso --stdio 2>/dev/null | grep -vE "^#|^$" | head -24 | cut -c1-110
