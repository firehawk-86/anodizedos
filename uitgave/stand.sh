#!/bin/bash
# stand.sh FOLDER: write down what is in the finished image of FOLDER (build/goed-...): FOLDER/stand.tsv, read by nieuw.py. Run it when an image has been approved.
# Lines: # date of the Debian set | package, version, source, source version, own (built by us) / over (we replace files of it) / -
set -e; cd "$(dirname "$0")/.."; F=$(realpath --relative-to=. "$1"); [ -s "$F/AnodizedOS-1.1-g5.iso" ] || { echo "usage: $0 build/goed-..."; exit 1; }
podman run --rm -v $PWD:/work localhost/poweros-build bash -c "set -e; cd /tmp; xorriso -indev /work/$F/AnodizedOS-1.1-g5.iso -osirrox on -extract /live/filesystem.squashfs /tmp/s >/dev/null 2>&1
unsquashfs -q -n -d r s 'var/lib/dpkg/*' usr/lib/anodizedos usr/lib/poweros-video etc/apt/sources.list.d >/dev/null 2>&1; python3 /work/uitgave/stand.py r > /work/$F/stand.tsv"
head -1 "$F/stand.tsv"; cut -f5 "$F/stand.tsv" | sort | uniq -c
