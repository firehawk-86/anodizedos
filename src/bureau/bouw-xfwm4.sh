#!/bin/bash
# bouw-xfwm4.sh (in a container of its own, like pwr-bureau): the window manager from the Debian source + xfwm4-focus.patch + xfwm4-titel.patch (title in the middle of the window), for the PowerPC 970. Only the program itself goes into Debian's own package (same version + poweros1); the rest stays as Debian built it.
# KAAL=1: without the patch, to compare. Result: build/debs/xfwm4_poweros1_ppc64.deb. About 10 minutes the first time, most of it the build room.
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; V=4.21.0; H=/work/build/bureau2; W=/b/xfwm4$KAAL-$V; c() { chroot $R "$@"; }
[ -f $R/klaar-xfwm4 ] || { sed 's/ plank glib2.0 gtk+3.0;/ xfwm4;/' /work/src/bureau/chroot.sh > /tmp/chroot-xfwm4.sh; grep -q 'nodoc,noudeb xfwm4;' /tmp/chroot-xfwm4.sh; bash /tmp/chroot-xfwm4.sh; touch $R/klaar-xfwm4; }
# the flags of debian/rules; no meson options there
export DEB_CFLAGS_APPEND='-mcpu=970 -maltivec' DEB_BUILD_MAINT_OPTIONS=hardening=+all DEB_LDFLAGS_MAINT_APPEND='-Wl,-O1 -Wl,-z,defs'
rm -rf $R$W; mkdir -p $R/b; cp -r $H/bron/xfwm4-$V $R$W; [ -n "$KAAL" ] || for q in focus titel; do patch -s -N -p1 -d $R$W < /work/src/bureau/xfwm4-$q.patch; done
c sh -c "cd $W && eval \$(dpkg-buildflags --export=sh) && meson setup b --wrap-mode=nodownload --buildtype=plain --prefix=/usr --sysconfdir=/etc --localstatedir=/var --libdir=lib/powerpc64-linux-gnu -Dpython.bytecompile=-1 > setup.txt 2>&1 || { tail -30 setup.txt; exit 1; }; sed -n '/^xfwm4 $V/,\$p' setup.txt; ninja -C b -j${JOBS:-10} src/xfwm4 | tail -2"
O=/tmp/xfwm4$KAAL; powerpc64-linux-gnu-strip --strip-unneeded -o $O $R$W/b/src/xfwm4
# the same libraries, functions and built-in texts as Debian's own
D=$(ls $R/var/cache/apt/archives/xfwm4_*_ppc64.deb 2>/dev/null | tail -1 || :); [ -n "$D" ] || { c sh -c "cd /var/cache/apt/archives && apt-get download xfwm4"; D=$(ls $R/var/cache/apt/archives/xfwm4_*_ppc64.deb | tail -1); }
rm -rf /tmp/p; dpkg-deb -R $D /tmp/p; P=/tmp/p/usr/bin/xfwm4; Z=$(dpkg-deb -f $D Version); case $Z in $V-*) ;; *) echo "Debian has $Z, the source here is $V"; exit 1;; esac
for v in $O $P; do n=/tmp/k-$(echo $v | tr / _); powerpc64-linux-gnu-readelf -Wd $v | grep -oE 'NEEDED.*|FLAGS.*' | sort > $n.a; powerpc64-linux-gnu-readelf -W --dyn-syms $v | awk 'NF>=8{print $4,$5,($7=="UND"?"needs":"has"),$8}' | sort -u > $n.b; strings -n 7 $v | grep -E '^[/a-z_%-]*/[a-zA-Z/_%-]*$|^4\.' | sort -u > $n.c; done
for k in a b c; do diff /tmp/k-$(echo $O | tr / _).$k /tmp/k-$(echo $P | tr / _).$k > /tmp/v && echo "same $k" || { echo "!! differs from Debian's in $k:"; head -12 /tmp/v; }; done; ls -la $O $P; [ -z "$KAAL" ] || exit 0
install -m755 $O $P; sed -i 's/^\(Version: .*\)$/\1+poweros1/' /tmp/p/DEBIAN/control; (cd /tmp/p; find usr etc -type f 2>/dev/null | grep -vxF -f <(sed 's/^\///' DEBIAN/conffiles 2>/dev/null; echo ' ') | LC_ALL=C sort | xargs md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -b /tmp/p /work/build/debs/xfwm4_poweros1_ppc64.deb; dpkg-deb -I /work/build/debs/xfwm4_poweros1_ppc64.deb | grep -E 'Version|Installed'; echo "XFWM4 DONE"
