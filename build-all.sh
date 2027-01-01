#!/bin/bash
# build-all.sh: whole system in one run. Result: a public image set and a private one (with overlay-prive) for the owner's own G5.
cd "$(dirname "$0")"; I=localhost/poweros-build; P="podman run --rm --privileged -v $PWD:/work"
python3 -I uitgave/beheerder.py build/debs/*.deb build/los/*.deb "$(ls -t build/kernel-vlot/linux-image-*.deb | head -1)" || exit 1   # our name in the packages we changed
for w in build/widgets/*; do find overlay -name "${w##*/}" -type f -exec cmp -s "$w" {} \; -print | grep -q . || { echo "overlay holds another ${w##*/} than build/widgets: copy the new one first"; exit 1; }; done
python3 tests/menukeuzes.py overlay/usr/share/anodizedos/grub.cfg iso/grub-live.cfg || { echo "a choice in the start menu would not start"; exit 1; }
[ build/talen.tar -nt build/rootfs-base.tar ] && [ build/talen.tar -nt overlay/usr/share/anodizedos/talen ] || bash rootfs/talen.sh || exit 1
rm -f build/AnodizedOS-1.1-g5{,-prive}.iso build/AnodizedOS-1.1-g5-usb{,-prive}.img build/live{,-prive}/filesystem.squashfs   # a step that fails must not leave the image of last time (what is good is in build/goed-*)
$P --name pwr-custom --tmpfs /tmp:size=14g $I /work/rootfs/customize.sh > build/custom.log 2>&1 || { echo "customize FAILED"; tail -20 build/custom.log; exit 1; }
grep -E 'BROKEN|^dpkg: error|initrd:|^!! ' build/custom.log
grep -q '^!! our own packages did not install' build/custom.log && { grep -A3 'dependency problems prevent' build/custom.log; exit 1; }   # no use in making images of that
img() { E="-e OUTDIR=$1 -e SUF=$2"; $P $E $I bash /work/iso/mkiso.sh > build/iso$2.log 2>&1 && $P $E --tmpfs /tmp:size=7g $I bash /work/iso/mkusb.sh > build/usb$2.log 2>&1 || { echo "image$2 FAILED"; tail -5 build/iso$2.log build/usb$2.log; return 1; }; }
img live-prive -prive & a=$!; img live "" & b=$!; g=0; wait $a || g=1; wait $b || g=1; ls -la build/*.iso build/*.img
for f in build/AnodizedOS-1.1-g5{,-prive}.iso build/AnodizedOS-1.1-g5-usb{,-prive}.img; do [ -s $f ] || { echo "missing: $f"; g=1; }; done; [ $g = 0 ] && echo "build done" || { echo "an image FAILED"; exit 1; }
