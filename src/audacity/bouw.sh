#!/bin/bash
# bouw.sh (in the container pwr-audacity, after kamer.sh): Audacity from Debian's source + big-endian-projects.patch, for the G5. Result: build/audacity/debs/.
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8; R=/tmp/r; V=3.7.8+dfsg-1; cd $R/b; rm -rf bron; dpkg-source --no-check -x audacity_$V.dsc bron | tail -1; cd bron
cp /src/audacity/*.patch debian/patches/; (cd /src/audacity; ls *.patch) >> debian/patches/series
{ printf 'audacity (%s+anodizedos1) unstable; urgency=medium\n\n  * Build for big endian processors: the sound in project files is turned round.\n\n -- AnodizedOS <anodizedos@proton.me>  Fri, 01 Jan 2027 12:00:00 +0100\n\n' "$V"; cat debian/changelog; } > /tmp/cl; cat /tmp/cl > debian/changelog
chroot $R sh -c "cd /b/bron && export CC=/pc/usr/bin/powerpc64-linux-gnu-gcc-16 CXX=/pc/usr/bin/powerpc64-linux-gnu-g++-16 DEB_CFLAGS_APPEND='-mcpu=970 -g0' DEB_CXXFLAGS_APPEND='-mcpu=970 -g0' DEB_BUILD_OPTIONS='nocheck nodoc noautodbgsym parallel=${JOBS:-12}' && dpkg-buildpackage -b -uc -us -d"
mkdir -p /work/build/audacity/debs; cp $R/b/*+anodizedos1_*.deb /work/build/audacity/debs/; ls -la /work/build/audacity/debs; echo "AUDACITY DONE $SECONDS s"
