#!/bin/bash
# bron.sh OUT [KEY]: the package source of AnodizedOS as one flat folder, ready to put online as the files of one GitHub release (or on any web server). Puts nothing online.
# KEY: the signing key in the user's own GnuPG; without it the source is not signed and only good for a test.
set -e; cd "$(dirname "$0")/.."; T=$(mkdir -p "$1"; realpath "$1"); K=$2; V=$(cat uitgave/versie); rm -f "$T"/*
neem() { n=$(basename "$1"); cp --reflink=auto "$1" "$T/.in.deb"; m=$(podman run --rm -v "$T":/t:ro localhost/poweros-build sh -c 'dpkg-deb -f /t/.in.deb Package Version Architecture' | awk '{print $2}' | paste -sd_); mv "$T/.in.deb" "$T/$(echo "$m" | sed 's/[^A-Za-z0-9._-]/-/g').deb"; }   # GitHub changes signs like + and ~ in names
D=build/uitgave/debs; neem $D/anodizedos-system_${V}_ppc64.deb; neem "$(ls -t $D/anodizedos-look_*_all.deb | head -1)"
for f in build/debs/*_ppc64.deb build/meegeleverd/*.deb build/los/*.deb ${KERN:-$(ls -t build/kernel-vlot/linux-image-*.deb | head -1)} $EXTRA; do neem "$f"; done
podman run --rm -v "$T":/t localhost/poweros-build sh -c 'cd /t && { command -v apt-ftparchive >/dev/null || { apt-get -qq update && apt-get -qq install -y --no-install-recommends apt-utils; } >/dev/null 2>&1; } && apt-ftparchive packages . > Packages && gzip -9kn Packages && xz -9k Packages && apt-ftparchive -o APT::FTPArchive::Release::Origin=AnodizedOS -o APT::FTPArchive::Release::Label=AnodizedOS -o APT::FTPArchive::Release::Suite=g5 -o APT::FTPArchive::Release::Codename=g5 -o APT::FTPArchive::Release::Architectures="ppc64 all" -o APT::FTPArchive::Release::Description="AnodizedOS '"$V"'" release . > /tmp/R && mv /tmp/R Release'
[ -z "$K" ] || { gpg --local-user "$K" --clearsign -o "$T/InRelease" "$T/Release"; gpg --export "$K" > "$T/anodizedos.gpg"; }
ls -la "$T" | awk '{print $5,$9}'; grep -c ^Package: "$T/Packages"
