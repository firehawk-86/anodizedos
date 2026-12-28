#!/bin/bash
# gotest.sh NAME TIMEOUT PACKAGES...: Go's own tests, built for the G5, on the emulated 970
cd "$(dirname "$0")" && . ./omgeving.sh; n=$1 t=$2; shift 2; cd go/src
GOPPC64=power4 GOARCH=ppc64 CGO_ENABLED=0 GO_TEST_TIMEOUT_SCALE=5 nice -n 10 timeout $((t+20)) $W/go/bin/go test -short -tags purego -vet=off -p 5 -timeout ${t}s -exec $W/g5exec.sh "$@" > $W/uit/test-$n.log 2>&1
echo "== $n: ok $(grep -c '^ok' $W/uit/test-$n.log), failed: $(grep -E '^FAIL\s+\S' $W/uit/test-$n.log | awk '{print $2}' | tr '\n' ' ')"
