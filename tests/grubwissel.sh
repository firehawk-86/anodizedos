#!/bin/bash
# grubwissel.sh IMAGE...: put a new grub.elf (first piece of iso/mkusb.sh) in the boot partition of finished stick images in build/. Runs in the container poweros-build:
#   podman run --rm -v $PWD:/work localhost/poweros-build bash /work/tests/grubwissel.sh AnodizedOS-1.0-g5-usb.img
set -e; T=/tmp/u; mkdir -p $T/g; export HOME=$T DEBIAN_FRONTEND=noninteractive
F=$(awk -v RS= '/^Package: grub-ieee1275-bin\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o $T/g.deb; dpkg-deb -x $T/g.deb $T/g; M=$T/g/usr/lib/grub/powerpc-ieee1275
{ which grub-mkimage && which hmount; } >/dev/null || (apt-get update -qq; apt-get install -y -qq --no-install-recommends grub-common grub2-common hfsutils) >/dev/null 2>&1
sed -n '/^cat > \$T\/early.cfg/,/anodizedos-grubkern/p' /work/iso/mkusb.sh > $T/stap.sh; . $T/stap.sh; cat $T/early.cfg; ls -la $T/grub.elf
for i in "$@"; do
  dd if=/work/build/$i of=$T/h.img bs=1M skip=1 count=32 status=none; hmount $T/h.img >/dev/null
  for p in :System:Library:CoreServices:grub.elf :grub.elf; do hdel $p; hcopy -r $T/grub.elf $p; done
  hls -la :System:Library:CoreServices; humount; dd if=$T/h.img of=/work/build/$i bs=1M seek=1 conv=notrunc status=none; echo "$i done"
done
