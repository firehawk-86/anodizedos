#!/bin/bash
# mkmap.sh: AnodizedOS live system as a folder for an existing Mac OS X (HFS+) volume; nothing is repartitioned.
# Start from Open Firmware: boot hd:3,\AnodizedOS\grub.elf   (3 = partition number of the volume). Result: build/map$SUF/AnodizedOS
set -e; T=$(mktemp -d); D=/work/build/map${SUF}/AnodizedOS; L=/work/build/${OUTDIR:-live}; rm -rf $D; mkdir -p $D/live
F=$(awk -v RS= '/^Package: grub-ieee1275-bin\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o $T/g.deb; dpkg-deb -x $T/g.deb $T/g; M=$T/g/usr/lib/grub/powerpc-ieee1275; which grub-mkimage >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends grub-common grub2-common) >/dev/null 2>&1
printf 'search --no-floppy --file --set=root /AnodizedOS/live/filesystem.squashfs\nset prefix=($root)/AnodizedOS\nconfigfile ($root)/AnodizedOS/grub.cfg\n' > $T/early.cfg
MENU=/work/overlay/usr/share/anodizedos/opstartmenu sh /work/overlay/usr/local/sbin/anodizedos-grubkern $M $T/early.cfg /AnodizedOS $D/grub.elf
cp -r $M $D/; sed 's|/live/filesystem.squashfs|/AnodizedOS/live/filesystem.squashfs|g; s|^set s=/live;|set s=/AnodizedOS/live;|; s|boot=live|boot=live live-media-path=/AnodizedOS/live|' /work/iso/grub-live.cfg > $D/grub.cfg
cp $L/{initrd.img,filesystem.squashfs} $D/live/; gzip -9 -n -c $L/vmlinux > $D/live/vmlinux.gz; (cd $D/..; find AnodizedOS -type f -print0 | sort -z | xargs -0 md5sum > AnodizedOS.md5); cat $D/grub.cfg; du -sh $D
