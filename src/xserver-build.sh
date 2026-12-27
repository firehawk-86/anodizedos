#!/bin/bash
# build Xorg and libglx for ppc64 with the AnodizedOS fixes (runs under qemu user emulation); source: build/xsrc (apt-get source xorg-server)
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; mkdir -p $R
tar xf /work/build/rootfs-base.tar --exclude='./dev/*' --exclude='./usr/lib/libreoffice' --exclude='./usr/lib/firefox' --exclude='./usr/share/doc' -C $R; for m in proc sys dev; do mount --rbind /$m $R/$m; done; rm -f $R/etc/resolv.conf; cat /etc/resolv.conf > $R/etc/resolv.conf
rm -f $R/etc/apt/sources.list $R/etc/apt/sources.list.d/*; cp /work/overlay/etc/apt/sources.list.d/anodizedos.sources $R/etc/apt/sources.list.d/
echo 'deb-src [trusted=yes] http://deb.debian.org/debian sid main' > $R/etc/apt/sources.list.d/src.list; mkdir -p $R/var/cache/apt/archives $R/b; cp -n /work/build/devcache/*.deb $R/var/cache/apt/archives/ 2>/dev/null || :
c() { chroot $R "$@"; }; c apt-get update -qq; c apt-get build-dep -y -qq --no-install-recommends -Pnocheck,nodoc,noudeb xorg-server; mkdir -p /work/build/devcache; cp -n $R/var/cache/apt/archives/*.deb /work/build/devcache/ || :
cp /work/build/xsrc/xorg-server_* $R/b/; c sh -c 'cd /b && dpkg-source -x xorg-server_*.dsc'; D=$(ls -d $R/b/xorg-server-*/); echo "source: $D"; python3 -I /work/src/patch_xserver.py $D
cd $D; sed -i 's/dh_auto_configure --builddirectory=debian\/build\/udeb/true/; /dh_auto_build --builddirectory=debian\/build\/udeb/d' debian/rules
export DEB_BUILD_OPTIONS="nocheck parallel=$(nproc)" DEB_CFLAGS_APPEND='-mcpu=970 -maltivec' DEB_BUILD_PROFILES='nocheck nodoc noudeb'; W=/b/$(basename $D); B=$D/debian/build/main
if [ "$1" = glx ]; then # only libglx.so: configure once, then the few directories it needs (container stays usable for another round)
  [ -f $B/Makefile ] || c sh -c "cd $W && dh_quilt_patch && dh_update_autotools_config && dh_autoreconf && debian/rules override_dh_auto_configure"
  c sh -c "cd $W/debian/build/main && make -j$(nproc) -C Xext libhashtable.la && make -j$(nproc) -C glx && make -j$(nproc) -C hw/xfree86/dixmods libglx.la"; cp $B/hw/xfree86/dixmods/.libs/libglx.so /work/build/libglx.patched.so; echo "glx build done"; exit 0
fi
c sh -c "cd $W && dpkg-buildpackage -B -uc -us --rules-target=build-arch"
B=$D/debian/build/main; cp $B/hw/xfree86/Xorg /work/build/Xorg.patched; cp $B/hw/xfree86/dixmods/.libs/libglx.so /work/build/libglx.patched.so; ls -la /work/build/*.patched*; echo "xserver build done"
