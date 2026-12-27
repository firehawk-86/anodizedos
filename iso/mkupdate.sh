#!/bin/bash
# mkupdate.sh LIST: build/poweros-update.squashfs = the files in LIST (paths under overlay/ or overlay-prive/) plus rebuilt packages; the live system lays it over filesystem.squashfs
set -e; U=/tmp/u; rm -rf $U; mkdir -p $U/etc/systemd/system/graphical.target.wants $U/var; cd /work
while read f; do t=$U/${f#overlay*/}; mkdir -p "$(dirname "$t")"; cp -a "$f" "$t"; done < $1
for d in /work/build/debs-mpv/mpv_*.deb; do dpkg-deb -x $d $U; done; rm -rf $U/usr/share/doc/mpv $U/usr/share/man; for f in etc/mpv; do [ -d /work/overlay/$f ] && cp -a /work/overlay/$f/. $U/$f/; done
ln -sfn /etc/systemd/system/anodizedos-gpufan.service $U/etc/systemd/system/graphical.target.wants/anodizedos-gpufan.service
chown -R 0:0 $U; find $U -type d -exec chmod 755 {} +; touch -d '+1 hour' $U/etc/.updated $U/var/.updated
mksquashfs $U /work/build/poweros-update.squashfs -comp zstd -b 1M -noappend -quiet -no-progress; ls -la /work/build/poweros-update.squashfs; cd $U; find . -type f | sort | head -40; ls -la usr/local/sbin
