#!/bin/bash
# put the patched Xorg program and libglx in Debian's own package (same source version, same modules)
set -e; mkdir -p /work/build/debs /tmp/x; dpkg-deb -R $(ls /work/build/aptcache/xserver-xorg-core_*.deb) /tmp/x
powerpc64-linux-gnu-strip --strip-unneeded -o /tmp/x/usr/lib/xorg/Xorg /work/build/Xorg.patched; chmod 755 /tmp/x/usr/lib/xorg/Xorg
G=$(cd /tmp/x; find . -name libglx.so); [ -n "$G" ]; powerpc64-linux-gnu-strip --strip-unneeded -o /tmp/x/$G /work/build/libglx.patched.so; chmod 644 /tmp/x/$G
sed -i 's/^\(Version: .*\)$/\1+poweros1/' /tmp/x/DEBIAN/control; (cd /tmp/x; find . -type f -not -path './DEBIAN/*' -printf '%P\0' | xargs -0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zxz -b /tmp/x /work/build/debs/xserver-xorg-core_poweros1_ppc64.deb; dpkg-deb -f /work/build/debs/*.deb Package Version Architecture; ls -la /tmp/x/usr/lib/xorg/Xorg
