#!/bin/sh
# pakket.sh DIR: our name and icon in the unpacked Debian package (src/ff153-pack.sh, before the md5sums): menu entry, icons and man page title. File names stay firefox, so links, dock and default browser keep working.
set -e; X=$1; H=$(cd "$(dirname "$0")" && pwd); D=$X/usr/share/applications/firefox.desktop; I=$X/usr/share/icons/hicolor
sed -i -E 's/^(Name(\[[^]]*\])?)=(Mozilla )?Firefox.*/\1=Anode/; s/^(X-GNOME-FullName(\[[^]]*\])?=).*/\1Anode/' "$D"
grep -q '^Keywords=' "$D" && sed -i 's/^Keywords=.*/Keywords=Anode;Firefox;Browser;Web;Internet;WWW;/' "$D" || sed -i '/^\[Desktop Entry\]/a Keywords=Anode;Firefox;Browser;Web;Internet;WWW;' "$D"
for s in 16 32 48 64 128; do install -m644 "$H/branding/default$s.png" "$I/${s}x$s/apps/firefox.png"; done
mkdir -p "$I/scalable/apps"; install -m644 "$H/icoon.svg" "$I/scalable/apps/firefox.svg"; install -m644 "$H/symbolisch.svg" "$I/symbolic/apps/firefox-symbolic.svg"
# Debian's package has loose settings that are read after those inside the browser: its brand file away, ours is inside; the list of tiles is ours too (zet.py, 6)
P=$X/usr/share/firefox/browser/defaults/preferences; rm -f "$P/firefox-branding.js"; [ ! -f "$P/firefox.js" ] || sed -i 's/^pref("browser.topsites.useRemoteSetting", true);/pref("browser.topsites.useRemoteSetting", false);/' "$P/firefox.js"
grep -E '^Name=|^Keywords=|^Icon=|^StartupWMClass=' "$D"; grep -n 'Name.*Firefox' "$D" || :
