#!/bin/bash
# na-keuring.sh NUMBER FOLDER LOG KEY: a version has passed its round (LOG holds ALL GOOD and DONE): keep the images in build/goed-FOLDER, write down what is in them, make the signed package source, the public folder and the G5 package, and rehearse the update from the version before on a copy of tests/run/doel(NUMBER-1).qcow2. Puts nothing online. Stops at the first fault.
# Example: bash uitgave/na-keuring.sh 22 1227 build/meting/keten22g.log KEY
set -e -o pipefail; cd "$(dirname "$0")/.."; N=$1 G=build/goed-$2 L=$3 K=$4; t() { echo "== $1 $(date +%T)"; }
grep -q "^ALL GOOD" $L && grep -q "^DONE" $L || { echo "$N has not passed"; exit 1; }; if grep "^FAIL" $L; then echo "$N has not passed"; exit 1; fi; for x in "good middle" "good focus" "good picture memory" "good launcher" "good pages" "good portal" "good bell"; do grep -q "^$x" $L || { echo "$N: no answer from the test: $x"; exit 1; }; done
t bar; python3 tests/balkproef.py   # who comes from an older version keeps the bar and gets the bell
t keep; mkdir -p $G; for f in build/AnodizedOS-1.1-g5.iso build/AnodizedOS-1.1-g5-prive.iso build/AnodizedOS-1.1-g5-usb.img build/AnodizedOS-1.1-g5-usb-prive.img; do cp --reflink=auto $f $G/; done; (cd $G; sha256sum AnodizedOS-* > SHA256SUMS; cat SHA256SUMS | cut -c1-16,65-)
t stand; bash uitgave/stand.sh $G
t source; bash uitgave/bron.sh build/uitgave/bron$N $K | tail -3; gpgv --keyring $PWD/overlay/usr/share/keyrings/anodizedos.gpg build/uitgave/bron$N/InRelease 2>&1 | tail -1
t g5; bash tests/g5-pakket.sh build/bijwerk-$N | tail -2
t rehearsal; export VM=pwr-u; cp --reflink=auto tests/run/doel$((N-1)).qcow2 tests/run/doel-u.qcow2; (bash tests/bijwerkproef.sh doel-u build/uitgave/bron$N > build/meting/bij$N.log 2>&1; echo "rehearsal over $(date +%T)" >> build/meting/bij$N.log) &
t github; [ ! -e build/uitgave/github$N ] || mv build/uitgave/github$N build/uitgave/github$N-$(date +%m%d%H%M)   # an earlier build of the same version
bash publiek/uitgave.sh build/uitgave/github$N $K | tail -4
wait; podman stop -t 5 pwr-u >/dev/null 2>&1 || true; tail -25 build/meting/bij$N.log
t history; bash uitgave/geschiedenis.sh $G/AnodizedOS-1.1-g5.iso | tail -2
t READY
