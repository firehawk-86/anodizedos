#!/bin/bash
# test: put the HFS boot partition from the new recipe on the already installed disk image (amd64 tools, same commands)
set -e; cd /tmp; which grub-mkimage >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends grub-common grub2-common) >/dev/null 2>&1
F=$(awk -v RS= '/^Package: grub-ieee1275-bin\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o g.deb; dpkg-deb -x g.deb /; qemu-img convert -O raw /work/tests/run/doel.qcow2 d.raw
U=$(python3 -c "
f=open('/tmp/d.raw','rb'); f.seek(12847104*512+1024+0x68); h=f.read(16).hex(); print('-'.join([h[:8],h[8:12],h[12:16],h[16:20],h[20:]]))"); echo "root $U"
truncate -s 128M h.img; mkdir -p /usr/share/anodizedos; cp -r /work/overlay/usr/share/anodizedos/boot /work/overlay/usr/share/anodizedos/opstartmenu /usr/share/anodizedos/; cp /work/overlay/usr/local/sbin/anodizedos-grubkern /usr/local/sbin/; sed 's/\[ -b "\$B" \]/[ -f "$B" ]/' /work/overlay/usr/local/sbin/anodizedos-opstart > o.sh; sh o.sh /tmp/h.img $U
dd if=h.img of=d.raw bs=1M seek=1 conv=notrunc status=none; mkdir r; debugfs -R 'ls -l /boot/grub' <(dd if=/dev/null) >/dev/null 2>&1 || true; qemu-img convert -O qcow2 d.raw /work/tests/run/doel2.qcow2; ls -la /work/tests/run/doel2.qcow2
