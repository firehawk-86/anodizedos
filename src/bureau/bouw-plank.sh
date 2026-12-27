#!/bin/bash
# bouw-plank.sh [los|deb] (in pwr-bureau, after chroot.sh): los = only libplank.so.1 for a quick test, deb = the packages, from the Debian source + src/bureau/plank-*.patch
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8; R=/tmp/r; V=0.11.89; H=/work/build/bureau2; c() { chroot $R "$@"; }
export DEB_BUILD_OPTIONS="nocheck parallel=3" DEB_CFLAGS_APPEND='-mcpu=970 -maltivec' DEB_BUILD_PROFILES='nocheck nodoc'
if [ "$1" = los ]; then W=/b/plank-$V; rsync -a --exclude=.pc $H/bron/plank-$V/ $R$W/
  [ -f $R$W/Makefile ] || c sh -c "cd $W && dh_autoreconf -- ./autogen.sh || dh_autoreconf; cd $W && eval \$(dpkg-buildflags --export=sh) && ./configure --prefix=/usr --libdir=/usr/lib/powerpc64-linux-gnu --disable-docs --disable-static"
  c sh -c "cd $W && make -j3 -C lib"; mkdir -p $H/los; cp -L $R$W/lib/.libs/libplank.so.1 $H/los/libplank.so.1; powerpc64-linux-gnu-strip --strip-unneeded -o $H/los/libplank.so.1 $H/los/libplank.so.1; ls -la $H/los
else  # libplank-common is not built here: ours keep asking for Debian's, of the version without +poweros
  W=/b/deb/plank-$V; N=$V-6+poweros1; rm -rf $R/b/deb; mkdir -p $R$W; rsync -a --exclude=.pc $H/bron/plank-$V.orig/ $R$W/; for p in sneller schaduwrand; do patch -s -p1 -d $R$W < /work/src/bureau/plank-$p.patch; done
  sed -i "s/libplank-common (= \${source:Version})/libplank-common (= $V-6)/" $R$W/debian/control; grep -n 'libplank-common (=' $R$W/debian/control
  sed -i "1i plank ($N) unstable; urgency=medium\n\n  * AnodizedOS: draw only what changes, see plank-sneller.patch; the shadow border of a window does not count as being in the way, see plank-schaduwrand.patch.\n\n -- AnodizedOS <anodizedos@proton.me>  Sat, 26 Dec 2026 12:00:00 +0100\n" $R$W/debian/changelog
  c sh -c "cd $W && dpkg-buildpackage -B -uc -us -d"; mkdir -p $H/debs; cp $R/b/deb/libplank1_*_ppc64.deb $H/debs/libplank1_poweros1_ppc64.deb; cp $R/b/deb/plank_*_ppc64.deb $H/debs/plank_poweros1_ppc64.deb; ls -la $R/b/deb/*.deb $H/debs
fi; echo "plank $1 klaar"
