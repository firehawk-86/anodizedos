#!/bin/bash
# jitproef.sh LIST[:FACTOR]...: (in the emulator) every list in the Firefox under /tmp/pgo-m/ff, one after another; result in /tmp/pgo-w/jit-LIST.log, crashes counted from the system log; ends with ALLES KLAAR in jitproef.log
cd /tmp/pgo-w; DISPLAY=:0 wmctrl -c AnodizedOS; exec > jitproef.log 2>&1
for r in "$@"; do n=${r%%:*}; m=1; [[ $r = *:* ]] && m=${r#*:}; J=$(date +%s); MAAL=$m MINMEM=150 python3 -u ronde.py jit-$n $n.txt > jit-$n.log 2>&1; c=$?; cp ff.log ff-$n.log
echo "== $n: exit $c, $(( $(date +%s)-J )) s, $(grep -c http jit-$n.log) lines, kernel: $(sudo journalctl -k --since @$J --no-pager | grep -ciE 'segfault|unhandled signal|illegal|oom-kill'), firefox: $(grep -ciE 'crash|assert|MOZ_|signal 11|exited unexpectedly' ff-$n.log)"; done; echo ALLES KLAAR
