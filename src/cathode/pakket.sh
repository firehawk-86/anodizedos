#!/bin/bash
# pakket.sh [FOLDER]: the package anodizedos-cathode -> build/cathode (or FOLDER, for example build/debs when it goes into the image). First bouw.sh. VERSIE: raise it at every change; an earlier version stays where it is.
set -e; cd "$(dirname "$0")/../.."; VERSIE=${VERSIE:-1.0-8}; UIT=${1:-build/cathode}; mkdir -p "$UIT"
podman run --rm -v "$PWD":/work -e V=$VERSIE -e UIT="$UIT" localhost/poweros-build bash -c '
set -e; T=/tmp/p; S=/work/src/cathode; I=$T/usr/share/icons/hicolor; install -Dm755 /work/build/cathode/cathode $T/usr/bin/cathode; install -Dm755 $S/cathode-zoek $T/usr/lib/anodizedos/cathode-zoek; install -Dm644 $S/cathode.desktop $T/usr/share/applications/cathode.desktop
install -Dm644 $S/icoon.svg $I/scalable/apps/anodizedos-cathode.svg; install -Dm644 $S/symbolisch.svg $I/symbolic/apps/anodizedos-cathode-symbolic.svg; for m in /work/build/cathode/icoon/*.png; do n=$(basename $m .png); install -Dm644 $m $I/${n}x$n/apps/anodizedos-cathode.png; done
install -Dm644 $S/LEESMIJ.md $T/usr/share/doc/anodizedos-cathode/README.md; install -Dm644 $S/copyright $T/usr/share/doc/anodizedos-cathode/copyright; mkdir -p $T/DEBIAN; cat > $T/DEBIAN/control <<C
Package: anodizedos-cathode
Version: $V
Architecture: ppc64
Maintainer: AnodizedOS <anodizedos@proton.me>
Bugs: https://github.com/firehawk-86/anodizedos/issues
Installed-Size: $(du -sk $T/usr | cut -f1)
Section: video
Priority: optional
Depends: libc6 (>= 2.34), libgtk-3-0t64, libsoup-3.0-0, libjson-glib-1.0-0, glib-networking, ca-certificates, mpv, yt-dlp, python3
Description: search and watch YouTube without its website
 Searches, follows channels and plays films with mpv inside its own window.
 Made for the Power Mac G5, where the website itself is too heavy.
C
N=_$V; [ "$UIT" != build/debs ] || N=; dpkg-deb --root-owner-group -Zxz -b $T /work/$UIT/anodizedos-cathode${N}_ppc64.deb   # build/debs knows one name for it: two versions next to each other put the older one into the image
dpkg-deb -c /work/$UIT/anodizedos-cathode${N}_ppc64.deb | cut -c1-11,24-'
