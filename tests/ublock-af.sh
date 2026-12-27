#!/bin/bash
# ublock-af.sh: start once with the start profile as it is now and wait until uBlock has fetched ALL lists again (the ones it brings along have no date, so it calls them too old and throws its engine away) and has written its ready-made engine, and leaves it alone for 100 s, then stop tidily -> /tmp/warm in the emulator, for ublock-skel.sh. Takes a few minutes by itself; look with: tests/vssh cat /tmp/warm.log
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}
timeout 20 tests/vssh 'for p in $(pgrep -f "[b]ash /tmp/stap") $(pgrep -f "[b]ash /tmp/af") $(pgrep -f "[p]ython3 s.py"); do kill -9 $p; done; pkill -9 -x firefox; sleep 1; sudo rm -rf /usr/share/mozilla/extensions/*/uBlock0*; rm -rf /tmp/nh /tmp/warm /tmp/wh; mkdir -p /tmp/wh; : > /tmp/warm.log' || :
tar cf - -C overlay/etc/skel .mozilla | timeout 30 tests/vssh 'tar xf - -C /tmp/wh && ls -d /tmp/wh/.mozilla'
timeout 15 tests/vssh 'cat > /tmp/af.sh; setsid nohup bash /tmp/af.sh >> /tmp/warm.log 2>&1 < /dev/null & sleep 1' <<'V'
export HOME=/tmp/wh; P=/tmp/wh/.mozilla/firefox/poweros.default; cd /tmp; s=$(date +%s); ok=0; firefox --headless about:blank > /tmp/wh.log 2>&1 &
for i in $(seq 120); do sleep 10; r=$(python3 - <<'P'
import sqlite3,glob
k=set()
for f in glob.glob('/tmp/wh/.mozilla/firefox/poweros.default/storage/default/moz-ext*/idb/*.sqlite'):
    try:
        for (x,) in sqlite3.connect('file:%s?mode=ro'%f.replace('^','%5E'),uri=True,timeout=5).execute('select key from object_data'): k.add(''.join(chr(b-1) if b>1 else '|' for b in x)[1:])
    except Exception as e: pass
want=['cache/'+x for x in ('easylist','easyprivacy','ublock-filters','ublock-badware','ublock-privacy','ublock-unbreak','ublock-quick-fixes')]
print(sum(x in k for x in want), sum('selfie/static' in x for x in k))
P
); set -- $r; echo "$(($(date +%s)-s)) s: $1 of 7 lists new, engine $2, uBlock $(ps -o time= -p $(pgrep -x WebExtensions | head -1))"; if [ "$1" -ge 7 ] && [ "$2" -ge 3 ]; then ok=$((ok+1)); [ $ok -ge 10 ] && break; else ok=0; fi; done
f=$(pgrep -x firefox | head -1); kill $f; for i in $(seq 60); do kill -0 $f 2>/dev/null || break; sleep 1; done; rm -rf /tmp/warm; mv $P /tmp/warm; [ $ok -ge 10 ] && echo READY || echo "NOT COMPLETE"
V
