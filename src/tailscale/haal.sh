#!/bin/bash
# haal.sh [GO-VERSION] [TAILSCALE-TAG]: fetch and check the sources, apply our fixes. After this: bouw-go.sh, bouw-tailscale.sh
cd "$(dirname "$0")" && . ./omgeving.sh && set -e; G=${1:-1.27.5} T=${2:-v1.106.7}; mkdir -p download uit/{g5,pc,vm} gopath cache
[ -d go-origineel ] || { F=go$G.linux-amd64.tar.gz; curl -sfL -o download/$F https://go.dev/dl/$F; S=$(curl -sfL 'https://go.dev/dl/?mode=json&include=all' | python3 -c "import json,sys;print([f['sha256'] for r in json.load(sys.stdin) for f in r['files'] if f['filename']=='$F'][0])"); echo "$S  download/$F" | sha256sum -c; mkdir go-origineel; tar xzf download/$F -C go-origineel --strip-components=1; }
[ -d tailscale ] || { git clone -q -c advice.detachedHead=false --depth 1 --branch $T https://github.com/tailscale/tailscale tailscale; mkdir -p tailscale/tstest/g5; cp test/*_test.go tailscale/tstest/g5/
 (cd tailscale; GOROOT=$W/go-origineel $W/go-origineel/bin/go mod download); D=$(cd tailscale; $W/go-origineel/bin/go list -m -f '{{.Dir}}' github.com/tailscale/wireguard-go); rm -rf ./wireguard-go; cp -r $D wireguard-go; chmod -R u+w wireguard-go
 python3 patches/tailscale.py tailscale wireguard-go; (cd tailscale; $W/go-origineel/bin/go mod edit -replace github.com/tailscale/wireguard-go=../wireguard-go); }
