#!/bin/bash
# build-all.sh: whole system in one run. Result: a public image set and a private one (with overlay-prive) for the owner's own G5.
cd "$(dirname "$0")"; I=localhost/poweros-build; P="podman run --rm --privileged -v $PWD:/work"
python3 -I uitgave/beheerder.py build/debs/*.deb build/los/*.deb "$(ls -t build/kernel-vlot/linux-image-*.deb | head -1)" || exit 1   # our name in the packages we changed
[ build/talen.tar -nt build/rootfs-base.tar ] && [ build/talen.tar -nt overlay/usr/share/anodizedos/talen ] || bash rootfs/talen.sh || exit 1
$P --name pwr-custom --tmpfs /tmp:size=14g $I /work/rootfs/customize.sh > build/custom.log 2>&1 || { echo "customize FAILED"; tail -20 build/custom.log; exit 1; }
grep -E 'BROKEN|^dpkg: error|initrd:|^!! ' build/custom.log
img() { E="-e OUTDIR=$1 -e SUF=$2"; $P $E $I bash /work/iso/mkiso.sh > build/iso$2.log 2>&1 && $P $E --tmpfs /tmp:size=7g $I bash /work/iso/mkusb.sh > build/usb$2.log 2>&1 || { echo "image$2 FAILED"; tail -5 build/iso$2.log build/usb$2.log; }; }
img live-prive -prive & img live "" & wait; ls -la build/*.iso build/*.img; echo "build done"
