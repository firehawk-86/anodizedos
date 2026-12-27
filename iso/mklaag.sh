#!/bin/bash
# mklaag.sh FILE...: build/poweros-update.squashfs with only these files (paths under overlay/), for a stick that already has the full version
cd "$(dirname "$0")/.."; for f in "$@"; do case $f in lib/*|bin/*|sbin/*|lib64/*) echo "STOP: /${f%%/*} would replace a link, nothing would start"; exit 1;; esac; [ -f overlay/$f ] || { echo "no overlay/$f"; exit 1; }; done
podman run --rm -v $PWD:/work localhost/poweros-build bash -c 'U=/tmp/l; mkdir $U; cd /work/overlay; cp --parents -a "$@" $U/; chown -R 0:0 $U; find $U -type d -exec chmod 755 {} +; rm -f /work/build/poweros-update.squashfs; mksquashfs $U /work/build/poweros-update.squashfs -comp zstd -noappend -quiet -no-progress; unsquashfs -ll /work/build/poweros-update.squashfs' x "$@"; ls -la build/poweros-update.squashfs
