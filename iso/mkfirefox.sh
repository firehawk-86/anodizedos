#!/bin/bash
# mkfirefox.sh (in the poweros-build container): build/poweros-firefox.squashfs = our Firefox package as an extra layer for the stick's /live folder
set -e; U=/tmp/ff; rm -rf $U; mkdir -p $U; dpkg-deb -x $(ls /work/build/debs/firefox*_poweros1_ppc64.deb) $U; rm -rf $U/usr/share/doc $U/usr/share/man; chown -R 0:0 $U
rm -f /work/build/poweros-firefox.squashfs; mksquashfs $U /work/build/poweros-firefox.squashfs -comp zstd -b 256K -noappend -quiet -no-progress; ls -la /work/build/poweros-firefox.squashfs
