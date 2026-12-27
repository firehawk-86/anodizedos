#!/bin/bash
# nouveau-g5.sh on|off: our own X driver for GeForce cards (src/nvidia/bouw-nouveau.sh) on the real G5; works after logging out once (ask the owner). The old file stays in /root/voor-flip/nouveau_drv.so.
cd "$(dirname "$0")/.."; F=/usr/lib/xorg/modules/drivers/nouveau_drv.so
case $1 in
on) D=build/debs/xserver-xorg-video-nouveau_poweros1_ppc64.deb; bsdtar -xOf $D "$(bsdtar -tf $D | grep '^data')" | bsdtar -xOf - .$F | tests/g5ssh "cat > /tmp/n.so; set -e; sudo mkdir -p /root/voor-flip; sudo test -e /root/voor-flip/nouveau_drv.so || sudo cp -p $F /root/voor-flip/; export LC_ALL=C; ldd -r /tmp/n.so 2>&1 | grep -i 'not found' && exit 1; readelf -d /tmp/n.so 2>/dev/null | grep -q BIND_NOW && exit 1; [ \$(stat -c %s /tmp/n.so) -gt 300000 ] || exit 1; sudo install -m 644 -o root -g root /tmp/n.so $F.new; sudo mv $F.new $F; rm /tmp/n.so; sync; ls -la $F; echo 'ready, log out once'";;
off) tests/g5ssh "sudo cp -p /root/voor-flip/nouveau_drv.so $F.new && sudo mv $F.new $F; sync; echo 'old driver back, log out once'";;
*) sed -n 2p "$0"; exit 1;; esac
