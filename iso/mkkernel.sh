#!/bin/bash
# mkkernel.sh (in poweros-build): build/poweros-kernel.squashfs = the modules of the lighter kernel (src/kernel-snel.sh) as a layer; kernel and initrd stand apart in build/live-snel
set -e; U=/tmp/kn; rm -rf $U; mkdir -p $U/x $U/r/usr/lib; dpkg-deb -x /work/build/kernel-snel-deb/linux-image-7.3.10-poweros2+_*.deb $U/x
mv $U/x/lib/modules $U/r/usr/lib/modules; rm -f $U/r/usr/lib/modules/*/build $U/r/usr/lib/modules/*/source; depmod -b $U/r/usr -m /lib/modules 7.3.10-poweros2+ 2>/dev/null || { mkdir -p $U/d; ln -s ../r/usr/lib $U/d/lib; depmod -b $U/d 7.3.10-poweros2+; }
ls $U/r/usr/lib/modules/*/modules.dep; for d in lib bin sbin lib64; do [ -e $U/r/$d ] && { echo "STOP: /$d"; exit 1; }; done
chown -R 0:0 $U/r; rm -f /work/build/poweros-kernel.squashfs; mksquashfs $U/r /work/build/poweros-kernel.squashfs -comp zstd -noappend -quiet -no-progress; ls -la /work/build/poweros-kernel.squashfs
