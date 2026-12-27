#!/bin/bash
# vmreeks.sh (in the emulator): all local recording rounds one after another; every round ends as /tmp/pgo-d/NAME.tar.gz, ready ones are skipped
cd /tmp/pgo-w; klaar() { sudo tar cf - -C /tmp pgo | gzip -1 | sudo tee /tmp/pgo-d/$1.tar.gz.n >/dev/null && sudo mv /tmp/pgo-d/$1.tar.gz.n /tmp/pgo-d/$1.tar.gz; find /tmp/pgo -type f -delete; echo "== $1 ready $(date +%T) $(stat -c %s /tmp/pgo-d/$1.tar.gz)"; }
[ -e /tmp/pgo-d/js.tar.gz ] || { (cd /tmp/pgo-m/www/snelheid; LLVM_PROFILE_FILE=/tmp/pgo/rustjs-%m.profraw /tmp/pgo-m/js/js oefen.js); klaar js; }
for r in ${RONDEN:-lokaal:3 mozilla:2 sp3:4}; do n=${r%:*}; [ -e /tmp/pgo-d/$n.tar.gz ] && continue; MAAL=${r#*:} python3 -u ronde.py $n lijst-$n.txt > $n.log 2>&1; c=$?; tail -3 $n.log; [ $c = 0 ] && klaar $n || { echo "== $n WENT WRONG, code $c"; sudo mkdir -p /tmp/pgo-d/fout-$n; sudo sh -c "mv /tmp/pgo/* /tmp/pgo-d/fout-$n/"; }; done; echo ALLES KLAAR
