#!/bin/bash
# g5reeks.sh "NAME:LIST:SECONDS ...": rounds on the real G5, each one turn of at most DUUR seconds under the lock (default 60, the usual length, too short for a round: set it higher only after agreement), PAUZE seconds free for the others after each
# "haal:NAME" in the list fetches the counters. A round that fails is tried once more. The kit must be there (g5.sh zet)
cd "$(dirname "$0")/../.."; export WACHT=2400 DUUR=${DUUR:-60}; for r in $1; do IFS=: read n l s <<< "$r"; echo "=== $n $l $(date +%T)"
if [ $n = haal ]; then tests/pgo/g5.sh haal $l; else for p in 1 2; do ENVX="HOU=1 MINMEM=200" tests/pgo/g5.sh ronde $n $l $s > build/ff153pgo/ronde-$n.log 2>&1; cat build/ff153pgo/ronde-$n.log; sleep ${PAUZE:-60}; grep -q "counter files" build/ff153pgo/ronde-$n.log && break; echo "$n FAILED ($p)"; done; fi; sleep 2; done; echo G5 KLAAR
