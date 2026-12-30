#!/bin/bash
# bouw-glib.sh (in pwr-bureau, after chroot.sh and the build needs of glib2.0): GLib with cheaper atomics for the 970; result: debs/libglib2.0-0t64_poweros1_ppc64.deb (Debian version number unchanged: other packages ask for exactly that one)
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8; R=/tmp/r; V=2.90.3; W=/b/glib2.0-$V; c() { chroot $R "$@"; }
export DEB_BUILD_OPTIONS="nocheck parallel=${JOBS:-3}" DEB_CFLAGS_APPEND='-mcpu=970 -maltivec' DEB_BUILD_PROFILES='nocheck nodoc nogir noinsttest noudeb'
rsync -a --delete --exclude=.pc --exclude=debian/build --exclude=obj-powerpc64-linux-gnu /work/build/bureau2/bron/glib2.0-$V/ $R$W/
c sh -c "cd $W && dpkg-buildpackage -B -uc -us -d -nc"
mkdir -p /work/build/bureau2/debs; rm -f /work/build/bureau2/debs/libglib2.0-0t64_poweros1_ppc64.deb; bash /work/src/bureau/glib-nummer.sh $R/b/libglib2.0-0t64_${V}-1_ppc64.deb /work/build/bureau2/debs/libglib2.0-0t64_poweros1_ppc64.deb; ls -la $R/b/*.deb; echo "glib klaar"
