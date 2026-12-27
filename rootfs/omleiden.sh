#!/bin/bash
# omleiden.sh ROOT OVERLAY: our files in the place of a file of a Debian package get a diversion, so an update puts Debian's beside ours (NAME.debian) and not over it.
# Without this the system would call itself Debian after an update of base-files (os-release).
set -e; R=$1; cat $R/var/lib/dpkg/info/*.list | sort -u > /tmp/van-debian; (cd $2; find usr \( -type f -o -type l \) | sed 's|^|/|') | sort -u > /tmp/van-ons
{ comm -12 /tmp/van-debian /tmp/van-ons; for f in libavcodec.so.62 libavutil.so.60 libswresample.so.6; do echo /usr/lib/powerpc64-linux-gnu/$f; done; } > $R/tmp/omleiden
chroot $R sh -c 'n=0; while read -r f; do dpkg-divert --quiet --local --no-rename --divert "$f.debian" --add "$f"; n=$((n+1)); done < /tmp/omleiden; echo "diversions: $n files of ours are safe from updates"'; rm -f $R/tmp/omleiden
