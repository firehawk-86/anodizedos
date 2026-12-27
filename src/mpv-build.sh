#!/bin/bash
# build mpv for ppc64 with patch_mpv.py (runs under qemu user emulation); result: build/debs/mpv_poweros1_ppc64.deb and libmpv2
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; mkdir -p $R
tar xf /work/build/rootfs-base.tar --exclude='./dev/*' --exclude='./usr/lib/libreoffice' --exclude='./usr/lib/firefox' --exclude='./usr/share/doc' -C $R; for m in proc sys dev; do mount --rbind /$m $R/$m; done; rm -f $R/etc/resolv.conf; cat /etc/resolv.conf > $R/etc/resolv.conf
rm -f $R/etc/apt/sources.list $R/etc/apt/sources.list.d/*; cp /work/overlay/etc/apt/sources.list.d/anodizedos.sources $R/etc/apt/sources.list.d/; echo 'deb-src [trusted=yes] http://deb.debian.org/debian sid main' > $R/etc/apt/sources.list.d/src.list
mkdir -p $R/var/cache/apt/archives $R/b /work/build/devcache; cp -n /work/build/devcache/*.deb $R/var/cache/apt/archives/ 2>/dev/null || :
c() { chroot $R "$@"; }; c apt-get update -qq; c apt-get build-dep -y -qq --no-install-recommends -Pnocheck,nodoc mpv; c apt-get install -y -qq --no-install-recommends liblua5.2-dev; cp -n $R/var/cache/apt/archives/*.deb /work/build/devcache/ || :
cp /work/build/mpvsrc/mpv_* $R/b/; c sh -c 'cd /b && dpkg-source -x mpv_*.dsc'; D=$(ls -d $R/b/mpv-*/); python3 -I /work/src/patch_mpv.py $D; W=/b/$(basename $D)
# LuaJIT does not start on ppc64 ("Could not initialize Lua"): no buttons in the picture and no automatic profiles; plain Lua 5.2 does
grep -q "Dlua=" $D/debian/rules && sed -i "s/-Dlua=[a-z0-9.]*/-Dlua=lua5.2/" $D/debian/rules || sed -i "0,/dh_auto_configure --/s//dh_auto_configure -- -Dlua=lua5.2/" $D/debian/rules; grep -n "Dlua=lua5.2" $D/debian/rules
export DEB_BUILD_OPTIONS="nocheck parallel=$(nproc)" DEB_CFLAGS_APPEND='-mcpu=970 -maltivec' DEB_BUILD_PROFILES='nocheck nodoc'
c sh -c "cd $W && dpkg-buildpackage -B -uc -us -d"; mkdir -p /work/build/debs-mpv
for p in mpv libmpv2; do cp $(ls $R/b/${p}_*_ppc64.deb | grep -v dbgsym) /work/build/debs-mpv/${p}_poweros1_ppc64.deb; done; # a version of its own: with Debian's number an installed computer would never get a newer build of ours. Raise it with every build
V=0.42.0-3+anodizedos${N:-1}; rm -rf /tmp/m; dpkg-deb -R /work/build/debs-mpv/mpv_poweros1_ppc64.deb /tmp/m; sed -i "s/^Version: .*/Version: $V/" /tmp/m/DEBIAN/control; dpkg-deb --root-owner-group -Zzstd -b /tmp/m /work/build/debs-mpv/mpv_poweros1_ppc64.deb
ls -la /work/build/debs-mpv; echo "mpv build done"
