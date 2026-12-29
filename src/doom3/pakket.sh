#!/bin/bash
# pakket.sh: the package anodizedos-doom3 -> build/los/ (packages that are only in the package source, never in the image: "Programs and Updates" installs them). Engine: src/dhewm3.sh; the game itself is not in it, see src/doom3/doom3.
# Runs on the PC, in the build container. VERSIE: raise the last number at every change.
set -e; cd "$(dirname "$0")/../.."; mkdir -p build/los; rm -f build/los/anodizedos-doom3_*.deb; VERSIE=${VERSIE:-1.5.5-1anodizedos4}; M=${M:-build/doom3/overlap}
podman run --rm -v "$PWD":/work -e V=$VERSIE -e M=$M localhost/poweros-build bash -c '
set -e; T=/tmp/p; D=$T/usr/share/doc/anodizedos-doom3; cd /work; install -Dm755 -t $T/usr/lib/anodizedos-doom3 $M/dhewm3 $M/base.so $M/d3xp.so; install -Dm755 src/doom3/doom3 $T/usr/games/doom3; install -Dm644 -t $T/usr/share/applications src/doom3/doom3.desktop
install -Dm644 build/doom3/dhewm3/COPYING.txt $D/copyright; for p in altivec meten overlap; do install -Dm644 src/dhewm3-$p.patch $D/$p.patch; done; install -Dm644 src/doom3/LEESMIJ.md $D/README.md
mkdir -p $T/DEBIAN; cat > $T/DEBIAN/control <<C
Package: anodizedos-doom3
Version: $V
Architecture: ppc64
Maintainer: AnodizedOS <anodizedos@proton.me>
Installed-Size: $(du -sk $T/usr | cut -f1)
Section: games
Priority: optional
Depends: libc6 (>= 2.43), libstdc++6, libsdl2-2.0-0, libopenal1, libcurl4t64, python3 (>= 3.11), python3-gi, gir1.2-gtk-3.0, ca-certificates
Recommends: mesa-utils
Homepage: https://dhewm3.org
Description: Doom 3 for the Power Mac G5
 The engine dhewm3 with the AltiVec code that id Software wrote for the Mac.
 The game itself is not included: the first start offers to fetch the free
 demo (485 MB), or takes over the files of a bought copy.
C
dpkg-deb --root-owner-group -Zxz -b $T /work/build/los/anodizedos-doom3_${V}_ppc64.deb; dpkg-deb -c /work/build/los/anodizedos-doom3_${V}_ppc64.deb | cut -c1-11,24-'
