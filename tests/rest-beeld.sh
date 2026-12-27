#!/bin/bash
# rest-beeld.sh (in localhost/poweros-build): a test squashfs from the private live system that exists now + the start improvements (rootfs/start-klaar.sh) + the kernel driver that brings the screen back (build/kernel-schermuit)
set -e; cd /tmp; unsquashfs -q -no-progress -d r /work/build/live-prive/filesystem.squashfs >/dev/null; R=/tmp/r; O=/work/build/rest-beeld; export QEMU_CPU=power7
for f in usr/local/sbin/anodizedos-live usr/local/sbin/anodizedos-install etc/systemd/system/anodizedos-vooruit.service; do cp --remove-destination /work/overlay/$f $R/$f; chown 0:0 $R/$f; done
cp --remove-destination /work/build/kernel-anodizedos/radeon.ko.xz $R/usr/lib/modules/7.3.10-anodizedos/kernel/drivers/gpu/drm/radeon/radeon.ko.xz
bash /work/rootfs/start-klaar.sh $R; ls $R/var/cache/fontconfig | wc -l; wc -l < /tmp/start-sort.txt
time mksquashfs $R $O/b.squashfs -comp zstd -b 256K -noappend -quiet -no-progress -processors 6 -sort /tmp/start-sort.txt; ls -la $O
