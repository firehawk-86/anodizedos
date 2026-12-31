#!/bin/bash
# kernel-kaal.sh PACKAGE.deb: take the ELF table of names (.symtab, .strtab) out of the kernel file in a kernel package of ours. Called by kernel-bij.sh; runs in the build container.
# 6 of the 36 MB: the boot loader reads them from the disk (0.6 s on a G5) or the stick (3 s, packed) and nobody uses them; the kernel has its own list of names inside (kallsyms), and
# System.map stays in the package. The kernel's own packed image (zImage) is stripped the same way by the kernel's makefiles.
set -e; D=$1; [ -s "$D" ] || { sed -n 2,4p "$0"; exit 1; }
command -v dpkg-deb >/dev/null || exec podman run --rm -v "$(dirname "$(readlink -f "$D")")":/d localhost/poweros-build bash -c "$(cat "$0")" kaal "/d/$(basename "$D")"
T=$(mktemp -d); trap 'rm -rf $T' EXIT; dpkg-deb -R "$D" $T/p; V=$(ls $T/p/boot/vmlinux-*); a=$(stat -c %s $V)
powerpc64-linux-gnu-readelf -S -W $V | grep -q ' \.symtab ' || { echo "$(basename $D): no table of names in it, nothing to do"; exit 0; }
powerpc64-linux-gnu-strip --strip-all $V; [ "$(powerpc64-linux-gnu-readelf -l -W $V | grep -c ' LOAD ')" -ge 1 ]
[ ! -e $T/p/DEBIAN/md5sums ] || (cd $T/p; find . -type f ! -path './DEBIAN/*' -printf '%P\0' | sort -z | xargs -r0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zzstd --build $T/p "$D.kaal" >/dev/null; mv -f "$D.kaal" "$D"; echo "$(basename $D): kernel file $a -> $(stat -c %s $V) bytes"
