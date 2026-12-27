#!/bin/bash
# bronweg.sh: the update check when our own package source is not online, when there is no connection, and when all is well (inside a container, no emulator)
cd "$(dirname "$0")/.."; podman run --rm -v $PWD/overlay:/o:ro -v $PWD/${1:-build/uitgave/bron19}:/bron:ro localhost/poweros-build bash -c '
L=/etc/apt/sources.list.d; rm -f /etc/apt/sources.list $L/*; dpkg --add-architecture ppc64; mkdir -p /usr/share/keyrings /var/lib/anodizedos; cp /o/usr/share/keyrings/anodizedos.gpg /usr/share/keyrings/; fout=0
b() { rm -f $L/*; for x in $1; do case $x in weg) sed s#/packages/#/bestaat-niet/# /o/etc/apt/sources.list.d/anodizedos-eigen.sources > $L/anodizedos-eigen.sources;; net) printf "Types: deb\nURIs: http://onbereikbaar.invalid/debian\nSuites: sid\nComponents: main\nTrusted: yes\n" > $L/net.sources;; goed) printf "Types: deb\nURIs: file:/bron/\nSuites: ./\nTrusted: yes\n" > $L/goed.sources;; esac; done; }
k() { b "$1"; a=$(python3 /o/usr/local/sbin/anodizedos-pakket lijst | tail -1 | cut -c1-90); rm -f /var/lib/anodizedos/gekeken; sh /o/usr/lib/anodizedos/updates-kijk; g=no; [ -e /var/lib/anodizedos/gekeken ] && g=yes
 [ "${a%% *}" = "$2" ] && [ $g = $3 ] && r="ok  " || { r=WRONG; fout=1; }; echo "$r sources: $1 -> window says: $a; done for today: $g (want $2, $3)"; }
k "goed" OK yes; k "goed weg" OK yes; k "goed net" FOUT no; k "goed weg net" FOUT no; exit $fout'
