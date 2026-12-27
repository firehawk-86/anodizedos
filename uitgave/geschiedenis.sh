#!/bin/bash
# geschiedenis.sh IMAGE.iso ...: checksums of our settings as earlier versions shipped them -> uitgave/etc-geschiedenis.tsv (added to what is there). The public images only.
cd "$(dirname "$0")/.."; for i in "$@"; do podman run --rm -v $PWD:/work:ro -v "$(realpath "$i")":/i.iso:ro localhost/poweros-build bash -c 'cd /tmp; xorriso -osirrox on -indev /i.iso -extract /live/filesystem.squashfs /tmp/s >/dev/null 2>&1; unsquashfs -q -n -d r s etc >/dev/null 2>&1; cd r; find etc -type f -print0 | xargs -0 sha256sum; python3 -I /work/uitgave/bijwerk-etc.py --donker .' | sed 's/^\([0-9a-f:d]*\)  /\1\t/' > /tmp/gs.$$; python3 -I - /tmp/gs.$$ <<'P'
import os, sys
F = "uitgave/etc-geschiedenis.tsv"; d = {}
for l in (open(F) if os.path.exists(F) else ()): p, *h = l.rstrip("\n").split("\t"); d[p] = h
O = {os.path.relpath(os.path.join(w, f), "overlay") for w, _, fs in os.walk("overlay/etc") for f in fs} | {"etc/ld.so.conf.d/00-anodizedos-gl.conf", "etc/initramfs-tools/conf.d/anodizedos"}; n = 0
for l in open(sys.argv[1]):
    h, p = l.rstrip("\n").split("\t")
    if p in O and h not in d.setdefault(p, []): d[p].append(h); n += 1
open(F, "w").write("".join("\t".join([p] + h) + "\n" for p, h in sorted(d.items()))); print(n, "new checksums,", len(d), "files")
P
rm /tmp/gs.$$; done
