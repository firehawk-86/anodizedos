#!/bin/bash
# speler-dec.sh tijd|md5|prof "PROGRAMS" "FILES" [ROUNDS] (runs on the G5, use speler-op-g5.sh): decoding only. tijd = seconds of processor and wall time, programs in turn; md5 = one checksum over all pictures; prof = functions
cd /tmp/spelers; M=$1 P=$2 F=$3 R=${4:-2}; Q=/tmp/spelers/perf; export TIMEFORMAT='%R wall %U user'
for f in $F; do case $M in
tijd) for r in $(seq $R); do for p in $P; do t=$( { time ./$p -nostdin -v error -threads ${T:-2} $X -i $f -map 0:v -f null - >/dev/null 2>e.txt; } 2>&1 ); echo "$f $p: $t $(head -c 80 e.txt)"; done; done;;
md5) for p in $P; do echo "$f $p $(./$p -nostdin -v error -threads 2 -i $f -map 0:v -f framemd5 - 2>/dev/null | grep -v '^#' | md5sum | cut -c1-32) $(./$p -nostdin -v error -threads 2 -i $f -map 0:v -f framemd5 - 2>/dev/null | grep -vc '^#') pictures"; done;;
prof) for p in $P; do LD_LIBRARY_PATH=$Q/usr/lib/powerpc64-linux-gnu $Q/usr/bin/perf record -F 499 -e cycles:u -o dec.data ./$p -nostdin -v error -threads 1 -t ${D:-7} -i $f -map 0:v -f null - 2>&1 | tail -1; echo "== $f $p"; LD_LIBRARY_PATH=$Q/usr/lib/powerpc64-linux-gnu $Q/usr/bin/perf report -i dec.data --stdio -s sym --percent-limit 1 2>/dev/null | grep -vE '^#|^$' | head -${LN:-28} | cut -c1-90; done;;
esac; done
