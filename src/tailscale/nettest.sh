#!/bin/bash
# nettest.sh DIR CPU [VAR=VALUE...]: uit/DIR/tailscaled on an emulated CPU against the PC version, through a private control server; result in uit/net-DIR.txt
cd "$(dirname "$0")" && . ./omgeving.sh; d=$1 c=$2; shift 2; cd tailscale; env "$@" G5DIR=$d QCPU=$c nice -n 5 timeout 62 $W/go/bin/go test -count=1 -v -timeout 58s -run TestG5 ./tstest/g5 > $W/uit/net-$d.txt 2>&1; echo "== $d on $c $*"; grep -vE "^20[0-9]{2}/" $W/uit/net-$d.txt | sed '/^goroutine/,$d' | grep -E "up after|pong|fetched|sent|Taildrop|Post|down|FAIL|ok|PASS|panic" | cut -c1-200
