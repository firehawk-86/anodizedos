#!/bin/bash
# ff153-pack.sh: put our own Firefox 153 build (src/ff153-cross.sh) in Debian's package; Debian's links, prefs and man pages stay. Runs in the poweros-build container.
set -e; N=/work/build/ff153/obj/dist/firefox; mkdir -p /work/build/debs /tmp/x; dpkg-deb -R "$(ls /work/build/aptcache/firefox_*_ppc64.deb)" /tmp/x; F=/tmp/x/usr/lib/firefox
for f in $(cd $N; find . -type f | sed 's#^\./##' | grep -vE '^(precomplete|removed-files|firefox-bin|browser/chrome/|browser/defaults/|defaults/pref/)'); do [ -L "$F/$f" ] && { echo "link kept: $f"; continue; }; mkdir -p "$(dirname "$F/$f")"; m=644; [ -x "$N/$f" ] && [[ $f != *.so ]] && m=755; install -m $m "$N/$f" "$F/$f"; done
(cd $F; find . -type f | sed 's#^\./##' | while read f; do [ -e "$N/$f" ] || echo "only in Debian's: $f"; done)
# a higher number after every change, or an installed system never gets the new one
sed -i 's/^Version: .*/Version: 153.9.0esr-1+poweros3/; s/libvpx11 ([^)]*)/libvpx12 (>= 1.16.0)/' /tmp/x/DEBIAN/control
rm -f /tmp/x/usr/share/firefox/browser/defaults/preferences/{firefox,debugger}.js   # Debian's loose copy of the default settings is of version 146 and wins from the 153 ones inside the browser; vendor.js (Debian's own choices) stays
sh /work/src/anode/pakket.sh /tmp/x   # name and icon in the menu
(cd /tmp/x; find . -type f -not -path './DEBIAN/*' -printf '%P\0' | xargs -0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zxz -b /tmp/x /work/build/debs/firefox153_poweros1_ppc64.deb; dpkg-deb -f /work/build/debs/firefox153_poweros1_ppc64.deb Package Version Depends
