#!/bin/bash
# talen.sh: the translations that build-rootfs.sh leaves out of the base system, for every language of the welcome window -> build/talen.tar (unpacked by customize.sh)
# Runs on the PC in the poweros-build container, about half a minute; needed again only after a new rootfs-base.tar or another list of languages.
# Everything installed or updated after the base gets them by itself: overlay/etc/dpkg/dpkg.cfg.d/zz-anodizedos lets them through.
[ -d /work ] || exec podman run --rm -v "$(cd "$(dirname "$0")/.." && pwd)":/work localhost/poweros-build bash /work/rootfs/talen.sh
set -e; cd /work/build; D=$(mktemp -d); mkdir $D/r; tar xOf rootfs-base.tar ./var/lib/dpkg/status | awk '/^Package:/{p=$2} /^Version:/{v=$2} /^Architecture:/{a=$2} /^$/{if (p) print p"_"v"_"a; p=""} END{if (p) print p"_"v"_"a}' | sort > $D/wil
L=$(cut -d. -f1 /work/overlay/usr/share/anodizedos/talen | sort -u); P=(); for l in $L; do for d in $l ${l%_*}; do case $d in en*|nl*) ;; *) P+=("./usr/share/locale/$d/LC_MESSAGES/*.mo");; esac; done; done
n=0; while read -r w; do f=aptcache/$(echo "$w" | sed 's/:/%3a/').deb; [ -e "$f" ] && echo "$f" || { echo "no package file: $w" >&2; n=$((n+1)); }; done < $D/wil > $D/heb
export D; printf '%s\n' "${P[@]}" > $D/pat; xargs -P 8 -n 1 sh -c 'dpkg-deb --fsys-tarfile "$0" | tar x -C $D/r --wildcards -T $D/pat 2>/dev/null; true' < $D/heb
tar c --owner=0 --group=0 --sort=name -C $D/r usr > talen.tar; echo "packages $(wc -l < $D/heb), without file $n; $(tar tf talen.tar | grep -c '\.mo$') translations, languages: $(ls $D/r/usr/share/locale | paste -sd' ')"; rm -rf $D
