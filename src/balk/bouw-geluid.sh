#!/bin/bash
# bouw-geluid.sh (in a container of its own: podman run --rm --privileged -v ~/Work/poweros:/work localhost/poweros-build bash /work/src/balk/bouw-geluid.sh): the volume menu in the bar from the Debian source + geluid-pictogram.patch.
# Only the plugin file goes into Debian's own package (same version + poweros1), like src/nvidia/bouw-nouveau.sh. Result: build/debs/xfce4-pulseaudio-plugin_poweros1_ppc64.deb. A few minutes, most of it the build room.
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; N=xfce4-pulseaudio-plugin; B=xfce4-pulseaudio-plugin; V=0.5.1-1; c() { chroot $R "$@"; }
sed "s/ plank glib2.0 gtk+3.0;/ $N;/" /work/src/bureau/chroot.sh > /tmp/chroot-n.sh; grep -q "nodoc,noudeb $N;" /tmp/chroot-n.sh; bash /tmp/chroot-n.sh; echo "room $SECONDS s"
mkdir -p $R/b/n; cat > $R/b/n/haal.sh <<X
cd /b/n; S=http://snapshot.debian.org/archive/debian/20261224T003423Z/pool/main/x/$N; for f in ${N}_0.5.1.orig.tar.xz ${N}_$V.debian.tar.xz ${N}_$V.dsc; do curl -sfLO "\$S/\$f"; done; dpkg-source --no-check -x ${N}_$V.dsc bron | tail -2; apt-get download -qq $B
X
c sh -c "command -v curl >/dev/null || apt-get install -qq -y --no-install-recommends curl ca-certificates >/dev/null; sh /b/n/haal.sh" 2>&1 | tail -4; ls $R/b/n; patch -N -p1 -d $R/b/n/bron < /work/src/balk/geluid-pictogram.patch; grep -A8 "^override_dh_auto_configure" $R/b/n/bron/debian/rules
c sh -c "cd /b/n/bron && export DEB_CFLAGS_APPEND=-mcpu=970 DEB_BUILD_MAINT_OPTIONS=hardening=+all && eval \$(dpkg-buildflags --export=sh) && meson setup o --wrap-mode=nodownload --buildtype=plain --prefix=/usr --sysconfdir=/etc --localstatedir=/var --libdir=lib/powerpc64-linux-gnu > /tmp/conf.txt 2>&1 || { tail -20 /tmp/conf.txt; cat meson_options.txt; exit 1; }; ninja -C o -j${JOBS:-12} > /tmp/make.txt 2>&1 || { tail -30 /tmp/make.txt; exit 1; }"
rm -rf /tmp/p; dpkg-deb -R $R/b/n/${B}_*_ppc64.deb /tmp/p; P=$(find /tmp/p/usr/lib -name '*pulseaudio*.so' | head -1); F=$(find $R/b/n/bron/o -name "$(basename $P)" | head -1); echo "$P <- $F"; O=/tmp/a.so; powerpc64-linux-gnu-strip --strip-unneeded -o $O $F
for v in $O $P; do n=/tmp/k-$(echo $v | tr / _); powerpc64-linux-gnu-readelf -Wd $v | grep -oE 'NEEDED.*|FLAGS.*' | sort > $n.a; powerpc64-linux-gnu-readelf -W --dyn-syms $v | awk 'NF>=8{print $4,$5,($7=="UND"?"needs":"has"),$8}' | sort -u > $n.b; done
for k in a b; do diff /tmp/k-$(echo $O | tr / _).$k /tmp/k-$(echo $P | tr / _).$k > /tmp/v && echo "same $k" || { echo "!! differs from Debian's in $k:"; head -12 /tmp/v; }; done; ls -la $O $P
install -m644 $O $P; sed -i 's/^\(Version: .*\)$/\1+poweros1/' /tmp/p/DEBIAN/control; (cd /tmp/p; find usr etc -type f 2>/dev/null | LC_ALL=C sort | xargs md5sum > DEBIAN/md5sums)
D=${UIT:-/work/build/debs}/${B}_poweros1_ppc64.deb; dpkg-deb --root-owner-group -b /tmp/p $D; dpkg-deb -I $D | grep -E 'Version|Installed'; echo "SOUND MENU DONE $SECONDS s"
