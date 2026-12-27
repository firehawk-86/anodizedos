#!/bin/bash
# controle.sh NAME: correctness of /tmp/kan/ffNAME on the real G5: colour pages (titels-g5.sh), colours up to the edges (rand.sh) and ordinary web pages (ronde.py); turns of at most 60 seconds
cd "$(dirname "$0")/../.."; F=/tmp/kan/ff$1/firefox; b() { flock -w 2400 build/g5.lock timeout 60 tests/g5ssh "$@"; sleep 3; }
for p in alfa canvas bewaar; do echo "== $p"; b "FF=$F bash /tmp/kan/titels-g5.sh $p"; done; echo "== rand"; for i in 1 2 3; do FF=$F tests/rand.sh > build/ff153pgo/rand.log 2>&1; grep -q "no turn" build/ff153pgo/rand.log || break; done; cat build/ff153pgo/rand.log
S=$(mktemp -d); cat tests/pgo/web[1-4].txt | awk 'NF{print $1,9,$3}' | split -l 3 - $S/w; tar cf - -C tests/pgo ronde.py -C $S . | flock -w 2400 build/g5.lock timeout 15 tests/g5ssh 'mkdir -p /tmp/pgo-w; tar xf - -C /tmp/pgo-w'
for l in $S/w*; do echo "== web $(basename $l)"; b "cd /tmp/pgo-w; HOU=1 MINMEM=200 FF=$F exec timeout -s TERM 54 python3 ronde.py web $(basename $l) 36; "; done; rm -r $S; echo CONTROLE KLAAR
