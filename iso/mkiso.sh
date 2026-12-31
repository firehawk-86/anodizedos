#!/bin/bash
set -e
which grub-mkrescue >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends grub-common grub2-common >/dev/null)
W=/tmp/iso; mkdir -p $W/live $W/boot/grub /tmp/g; F=$(awk -v RS= '/^Package: grub-ieee1275-bin\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o /tmp/g.deb; dpkg-deb -x /tmp/g.deb /tmp/g
cp -l /work/build/${OUTDIR:-live}/{initrd.img,filesystem.squashfs} $W/live/ 2>/dev/null || cp /work/build/${OUTDIR:-live}/{initrd.img,filesystem.squashfs} $W/live/
gzip -9 -n -c /work/build/${OUTDIR:-live}/vmlinux > $W/live/vmlinux.gz
cp /work/iso/grub-live.cfg $W/boot/grub/grub.cfg; tar cf $W/boot/grub/menu.tar --format=ustar --sort=name --owner=0 --group=0 --mtime=@0 -C /work/overlay/usr/share/anodizedos/opstartmenu .; mkdir -p $W/.disk; echo "AnodizedOS 1.1 G5 $(date +%Y%m%d)" > $W/.disk/info
# our own picture on the Option screen instead of the GNU head
python3 /work/src/opstartplaatje/maak.py --neem /work/overlay/usr/share/anodizedos/boot/BootX /tmp/g/usr/lib/grub/powerpc-ieee1275/grub.chrp
grub-mkrescue --version; ls /tmp/g/usr/lib/grub
grub-mkrescue -d /tmp/g/usr/lib/grub/powerpc-ieee1275 --product-name=AnodizedOS --product-version=1.1 -o /work/build/AnodizedOS-1.1-g5${SUF}.iso $W -- -volid ANODIZEDOS > /tmp/mk.txt 2>&1 || { tail -20 /tmp/mk.txt; echo '!! no disc image'; exit 1; }; tail -6 /tmp/mk.txt
# a plain ELF image too, for "boot cd:,\boot\grub\powerpc.elf"
xorriso -indev /work/build/AnodizedOS-1.1-g5${SUF}.iso -find / -maxdepth 5 -not -path '*/powerpc-ieee1275/*' 2>/dev/null | grep -v '/boot/grub/fonts\|locale' | head -40; ls -la /work/build/*.iso
