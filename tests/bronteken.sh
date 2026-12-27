#!/bin/bash
# bronteken.sh FOLDER: does the system take the signed package source of uitgave/bron.sh, and refuse one that was changed, one without a signature and one signed by somebody else? In a container, nothing goes online.
cd "$(dirname "$0")/.."; G=$(mktemp -d); trap 'GNUPGHOME=$G gpgconf --kill all; rm -rf "$G"' EXIT   # a key for one minute, in a folder of its own
GNUPGHOME=$G gpg --batch --quiet --passphrase '' --quick-gen-key "somebody else" ed25519 2>/dev/null; mkdir $G/uit; GNUPGHOME=$G gpg --batch --quiet --clearsign -o $G/uit/InRelease "$1/Release"
podman run --rm -v $G/uit:/vreemd:ro -v $PWD/overlay:/o:ro -v $PWD/$1:/bron:ro localhost/poweros-build bash -c '
L=/etc/apt/sources.list.d; rm -f /etc/apt/sources.list $L/*; dpkg --add-architecture ppc64; mkdir -p /usr/share/keyrings /var/lib/anodizedos /t; cp /o/usr/share/keyrings/anodizedos.gpg /usr/share/keyrings/; fout=0
sed "s#^URIs:.*#URIs: file:/t/#" /o/etc/apt/sources.list.d/anodizedos-eigen.sources > $L/eigen.sources; grep -E "Signed-By|Trusted|URIs" $L/eigen.sources
nieuw() { rm -rf /t/* /var/lib/apt/lists/*; cp /bron/Packages* /bron/Release /bron/InRelease /t/; cp /bron/anodizedos-look_*.deb /t/; }
k() { u=$(LC_ALL=C apt-get -q update 2>&1); e=$?; n=$(apt-cache pkgnames anodizedos-system 2>/dev/null | grep -c .); if [ $e = 0 ] && [ $n -gt 0 ]; then a=taken; else a=refused; fi; [ $a = $2 ] && r="ok  " || { r=WRONG; fout=1; }; echo "$r $1: $a   $(echo "$u" | grep -E "^(E|W):" | head -1 | cut -c1-150)"; }
nieuw; k "signed with our key" taken
d=$(cd /tmp; apt-get -q download anodizedos-look 2>&1 | tail -1 | cut -c1-90); ls /tmp/anodizedos-look_*.deb >/dev/null 2>&1 && echo "ok   a package from it arrives" || { echo "WRONG no package: $d"; fout=1; }
nieuw; echo "Description: changed" >> /t/Packages; rm /t/Packages.*; k "list changed after signing" refused
nieuw; rm /t/InRelease; k "without a signature" refused
nieuw; cp /vreemd/InRelease /t/; k "signed by somebody else" refused
nieuw; cd /t; f=$(ls anodizedos-look_*.deb); printf x >> $f; k "package changed, list good" taken; cd /tmp; rm -f *.deb; apt-get -q download anodizedos-look >/dev/null 2>&1; ls /tmp/anodizedos-look_*.deb >/dev/null 2>&1 && { echo "WRONG the changed package was taken"; fout=1; } || echo "ok   the changed package is refused"
exit $fout'
