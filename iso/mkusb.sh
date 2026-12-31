#!/bin/bash
# USB stick image for the G5: Apple partition map, HFS boot partition (tbxi), ext4 with the live system
set -e; O=/work/build/AnodizedOS-1.1-g5-usb${SUF}.img; T=/tmp/u; mkdir -p $T/{g,l/live,l/boot/grub,iso}
F=$(awk -v RS= '/^Package: grub-ieee1275-bin\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o $T/g.deb; dpkg-deb -x $T/g.deb $T/g; M=$T/g/usr/lib/grub/powerpc-ieee1275; which grub-mkimage >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends grub-common grub2-common) >/dev/null 2>&1
C=$T/c; cp -r /work/overlay/usr/share/anodizedos/boot $C
# An installed disk starts with "load" and "go" (needed for one Mac with two disks, 2026-12-31, good on two real Macs). The stick keeps "boot": every real Mac so far has started it with that.
python3 -I - $C/BootX <<'PY'
import sys; p = sys.argv[1]; b = open(p, "rb").read(); r = b"&device;:&partition;,\\System\\Library\\CoreServices\\grub.elf\n"; assert b.count(b"\nload " + r + b"go\n") == 1
open(p, "wb").write(b.replace(b"\nload " + r + b"go\n", b"\nboot " + r))
PY
# The system is on partition 3 of the disk GRUB came from: look there first, and on all disks (slow in this firmware) only when it is not there. This first piece does not know "if".
cat > $T/early.cfg <<'E'
regexp --set=1:d '^(.*),[a-z]*[0-9]+$' "$root"
search --no-floppy --file --set=root --hint="$d,apple3" /live/filesystem.squashfs
set prefix=($root)/boot/grub
configfile ($root)/boot/grub/grub.cfg
E
MENU=/work/overlay/usr/share/anodizedos/opstartmenu sh /work/overlay/usr/local/sbin/anodizedos-grubkern $M $T/early.cfg /boot/grub $T/grub.elf time   # GRUB with the graphical menu inside
cp -r $M $T/l/boot/grub/; rm -f $T/l/boot/grub/powerpc-ieee1275/{grub.chrp,bootinfo.txt}; cp /work/iso/grub-live.cfg $T/l/boot/grub/grub.cfg; ln /work/build/${OUTDIR:-live}/{initrd.img,filesystem.squashfs} $T/l/live/ 2>/dev/null || cp /work/build/${OUTDIR:-live}/{initrd.img,filesystem.squashfs} $T/l/live/
# What the firmware has to read goes on a small ISO 9660 partition of its own (4): it reads the stick at some 0.35 MB per second, in pieces of 32 KB from ext4 but in long runs from ISO 9660.
# start/vmlinux.xz is the smallest (with xz's filter for PowerPC code: 0.45 MB less, GRUB for this processor knows it), vmlinux.gz the reserve (menu, Troubleshooting) and is only read when chosen.
mkdir -p $T/s/start; xz -k -c --check=crc32 --powerpc --lzma2=preset=9e,dict=4MiB /work/build/${OUTDIR:-live}/vmlinux > $T/s/start/vmlinux.xz; gzip -9 -n -c /work/build/${OUTDIR:-live}/vmlinux > $T/s/start/vmlinux.gz; cp /work/build/${OUTDIR:-live}/initrd.img $T/s/start/
which xorriso >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends xorriso) >/dev/null 2>&1; xorriso -as mkisofs -quiet -R -V ANODIZEDSTART -o $T/s.img $T/s; ls -la $T/s/start; Z=$(( $(stat -c %s $T/s.img) / 1048576 + 2 ))
S=$(( $(du -sm $T/l | cut -f1) + 400 )); rm -f $O; truncate -s $((S + 70 + Z))M $O
parted -s $O mklabel mac mkpart AnodizedOS-boot hfs 1MiB 33MiB mkpart AnodizedOS-live ext4 33MiB $((S + 33))MiB mkpart AnodizedOS-start ext2 $((S + 33))MiB $((S + 33 + Z))MiB set 2 boot on
truncate -s 32M $T/h.img; export HOME=$T; hformat -l AnodizedOS $T/h.img >/dev/null; hmount $T/h.img >/dev/null; hmkdir :System; hmkdir :System:Library; hmkdir :System:Library:CoreServices; cp $T/grub.elf $C/grub.elf
for f in BootX grub.elf SystemVersion.plist .disk_label; do hcopy -r $C/$f :System:Library:CoreServices:$f; done; hcopy -r $C/BootX :ofboot.b; hcopy -r $T/grub.elf :grub.elf; hattrib -t tbxi -c chrp :System:Library:CoreServices:BootX; hattrib -t tbxj -c chrp :System:Library:CoreServices:.disk_label; hattrib -t tbxi -c chrp :ofboot.b; hattrib -b :System:Library:CoreServices; hls -la :System:Library:CoreServices; humount
strings $C/BootX | grep -A3 -i 'boot-script' | head -5
mkfs.ext4 -q -L ANODIZEDOS -m 0 -O ^has_journal,^metadata_csum,^orphan_file -d $T/l $T/l.img ${S}M
dd if=$T/h.img of=$O bs=1M seek=1 conv=notrunc status=none; dd if=$T/l.img of=$O bs=1M seek=33 conv=notrunc,sparse status=none; dd if=$T/s.img of=$O bs=1M seek=$((S + 33)) conv=notrunc status=none
parted -s $O print; ls -la $O
