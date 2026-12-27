#!/bin/bash
# chroot.sh (in the container pwr-bureau): ppc64 build room in /tmp/r with the build needs of plank, glib2.0 and gtk+3.0
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; mkdir -p $R
[ -d $R/usr ] || tar xf /work/build/rootfs-base.tar --exclude='./dev/*' --exclude='./usr/lib/libreoffice' --exclude='./usr/lib/firefox' --exclude='./usr/share/doc' -C $R
for m in proc sys dev; do mountpoint -q $R/$m || mount --rbind /$m $R/$m; done; rm -f $R/etc/resolv.conf; cat /etc/resolv.conf > $R/etc/resolv.conf
rm -f $R/etc/apt/sources.list $R/etc/apt/sources.list.d/*; cp /work/overlay/etc/apt/sources.list.d/anodizedos.sources $R/etc/apt/sources.list.d/; echo 'deb-src [trusted=yes] http://deb.debian.org/debian sid main' > $R/etc/apt/sources.list.d/src.list
mkdir -p $R/var/cache/apt/archives $R/b /work/build/bureau2/devcache; cp -n /work/build/devcache/*.deb $R/var/cache/apt/archives/ 2>/dev/null || :
c() { chroot $R "$@"; }; c apt-get update -qq; c apt-get build-dep -y -qq --no-install-recommends -Pnocheck,nodoc,noudeb plank glib2.0 gtk+3.0; cp -n $R/var/cache/apt/archives/*.deb /work/build/bureau2/devcache/ || :
echo "chroot ready"
