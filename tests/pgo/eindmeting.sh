#!/bin/bash
# eindmeting.sh ROUNDS NAME NAME: start, page and JavaScript speed of the Firefoxes /tmp/kan/ffNAME on the real G5, in turns A B A B; every measurement is one turn under the lock of at most 60 seconds
# JavaScript: js.js in the js shells build/ff153pgo/js-NAME (stripped); raw numbers: build/ff153pgo/eindmeting.txt
cd "$(dirname "$0")/../.."; R=$1; shift; b() { flock -w 2400 build/g5.lock timeout 60 tests/g5ssh "$@"; sleep 2; }; U=build/ff153pgo/eindmeting.txt; echo "=== $(date '+%F %T') $*" >> $U
flock -w 2400 build/g5.lock bash -c 'tar cf - -C tests/pgo meet.py | timeout 9 tests/g5ssh "mkdir -p /tmp/pgo-w; tar xf - -C /tmp/pgo-w; ls -ld --time-style=+%H:%M /tmp/kan/ff*/libxul.so; ls /tmp/snelheid | wc -l; free -m | sed -n 2p"' | tee -a $U
for a in "$@"; do flock -w 2400 build/g5.lock timeout 50 tests/g5ssh "cat > /tmp/pgo-w/js-$a; chmod +x /tmp/pgo-w/js-$a" < build/ff153pgo/js-$a; b python3 /tmp/pgo-w/meet.py /tmp/kan/ff$a leeg.html; done
for r in $(seq $R); do for a in "$@"; do
  b "M='python3 /tmp/pgo-w/meet.py /tmp/kan/ff$a'; \$M leeg.html 12; \$M spin.html 27; cd /tmp/snelheid; for i in 1 2; do /tmp/pgo-w/js-$a js.js | sed 's/^/js $a: /'; done"
  b python3 /tmp/pgo-w/meet.py /tmp/kan/ff$a index.html 46; done; done 2>&1 | tee -a $U
echo KLAAR
