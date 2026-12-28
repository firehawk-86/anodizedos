#!/bin/bash
# vmtest.sh: Tailscale with a real tun device on the kernel of AnodizedOS 26, in a container and a network of its own (~/Work/poweros read-only)
cd "$(dirname "$0")"; P=~/Work/poweros; K=$P/build/linux-vlot-7.3.11/debian/linux-image-7.3.11-anodizedos2
timeout 170 podman run --rm --name ats-vm --cap-add NET_ADMIN -e EXTRA="$EXTRA" -v $P:/work:ro -v $K:/k:ro -v $PWD:/ts localhost/poweros-build bash /ts/vm/start.sh; tr -d '\r' < uit/vm/ser | tail -${1:-60} | cut -c1-200; echo ------; grep -vE "^20[0-9]{2}/" uit/vm/pc.log | cut -c1-250 | tail -25
