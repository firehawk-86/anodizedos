#!/bin/bash
# vterijen.sh, in a throwaway container: podman run --rm --privileged -v $PWD:/work -v ~/Work/poweros/build/rootfs-base.tar:/basis.tar:ro localhost/poweros-build bash /work/src/bureau/proef/vterijen.sh
# Builds vterijen for ppc64 against the libvte-2.91-dev of Debian, puts it with Xvfb and both libraries (oud: of Debian, nieuw: ours) in build/debs/vte-proef and tries it in the emulator, 2 min. For tests/vteproef-g5.sh.
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; U=/work/build/debs/vte-proef; L=usr/lib/powerpc64-linux-gnu; c() { chroot $R "$@"; }
mkdir -p $R $U/oud $U/nieuw; tar xf /basis.tar --exclude='./dev/*' --exclude='./usr/lib/libreoffice' --exclude='./usr/lib/firefox' --exclude='./usr/share/doc' -C $R
for m in proc sys dev; do mount --rbind /$m $R/$m; done; rm -f $R/etc/resolv.conf; cat /etc/resolv.conf > $R/etc/resolv.conf
rm -f $R/etc/apt/sources.list $R/etc/apt/sources.list.d/*; cp /work/overlay/etc/apt/sources.list.d/anodizedos.sources $R/etc/apt/sources.list.d/
c apt-get update -qq; c apt-get install -y -qq --no-install-recommends gcc libc6-dev pkg-config libgtk-3-dev libvte-2.91-dev libx11-dev xvfb fonts-dejavu-core >/tmp/apt.txt 2>&1 || { tail -20 /tmp/apt.txt; exit 1; }; echo "room $SECONDS s"
c dpkg-query -W libvte-2.91-0 libvte-2.91-dev xvfb libpixman-1-0
mkdir -p $R/b; cp /work/src/bureau/proef/vterijen.c $R/b/; c sh -c 'cd /b && gcc -O1 -o vterijen vterijen.c $(pkg-config --cflags --libs vte-2.91 gtk+-3.0) -lX11'
cp $R/b/vterijen $R/usr/bin/Xvfb $U/
(cd $R/b && chroot $R sh -c 'cd /b && rm -f libvte*.deb && apt-get download -qq libvte-2.91-0=0.84.3-2'); dpkg-deb -x $R/b/libvte-2.91-0_*.deb /tmp/oud; dpkg-deb -x /work/build/debs/libvte-2.91-0_poweros1_ppc64.deb /tmp/nieuw
for w in oud nieuw; do cp -L /tmp/$w/$L/libvte-2.91.so.0 $U/$w/; done; sha256sum $U/oud/* $U/nieuw/* $U/vterijen $U/Xvfb
c ldd /usr/bin/Xvfb > $U/xvfb-ldd.txt; cp -r $U $R/b/p
for w in oud nieuw; do c sh -c "cd /b/p; ./Xvfb :7 -screen 0 1000x700x24 >/tmp/x.txt 2>&1 & p=\$!; sleep 6; DISPLAY=:7 GDK_BACKEND=x11 NO_AT_BRIDGE=1 HOME=/tmp LD_LIBRARY_PATH=/b/p/$w timeout 300 /b/p/vterijen $w 60 2>/tmp/vf.txt; echo \"$w: exit \$?\"; kill \$p"; done; chown -R $(stat -c %u:%g /work/src) $U; echo "TRIAL DONE $SECONDS s"
