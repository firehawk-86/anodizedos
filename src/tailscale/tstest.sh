#!/bin/bash
# tstest.sh NAME TIMEOUT PACKAGES...: Tailscale's own tests, built for the G5, on the emulated 970
cd "$(dirname "$0")" && . ./omgeving.sh; n=$1 t=$2; shift 2; cd tailscale
GOPPC64=power4 GOARCH=ppc64 CGO_ENABLED=0 nice -n 10 timeout $((t+15)) $W/go/bin/go test -short -tags purego -vet=off -p 4 -timeout ${t}s -exec $W/g5exec.sh "$@" > $W/uit/ts-$n.log 2>&1
echo "== $n: ok $(grep -c '^ok' $W/uit/ts-$n.log), failed: $(grep -E '^FAIL\s+\S' $W/uit/ts-$n.log | awk '{print $2}' | tr '\n' ' ')"; grep -E "^\s*--- FAIL|^panic:|SIGILL|cannot|Unsupported" $W/uit/ts-$n.log | sort | uniq -c | sort -rn | head -12
