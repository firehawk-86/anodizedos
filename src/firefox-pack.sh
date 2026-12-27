#!/bin/bash
# put our own Firefox build (src/firefox-cross.sh) in Debian's package; Debian's links, prefs and man pages stay. Runs in the poweros-build container.
set -e; N=/work/build/ffsrc/obj/dist/firefox; mkdir -p /work/build/debs /tmp/x; dpkg-deb -R "$(ls /work/build/aptcache/firefox_*_ppc64.deb)" /tmp/x; F=/tmp/x/usr/lib/firefox
for f in $(cd $N; find . -type f | sed 's#^\./##' | grep -vE '^(precomplete|removed-files|firefox-bin|browser/chrome/|browser/defaults/|defaults/pref/)'); do [ -L "$F/$f" ] && { echo "link kept: $f"; continue; }; mkdir -p "$(dirname "$F/$f")"; m=644; [ -x "$N/$f" ] && [[ $f != *.so ]] && m=755; install -m $m "$N/$f" "$F/$f"; done
(cd $F; find . -type f | sed 's#^\./##' | while read f; do [ -e "$N/$f" ] || echo "only in Debian's: $f"; done)
sed -i 's/^\(Version: .*\)$/\1+poweros1/; s/libvpx11 ([^)]*)/libvpx12 (>= 1.16.0)/' /tmp/x/DEBIAN/control
(cd /tmp/x; find . -type f -not -path './DEBIAN/*' -printf '%P\0' | xargs -0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zxz -b /tmp/x /work/build/debs/firefox_poweros1_ppc64.deb; dpkg-deb -f /work/build/debs/firefox_poweros1_ppc64.deb Package Version Depends
