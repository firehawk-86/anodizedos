#!/bin/bash
# kamer.sh (as root in the container pwr-audacity: podman run -d --privileged --name pwr-audacity -v ~/Work/poweros:/work -v ~/Work/poweros-v33/src:/src:ro localhost/poweros-build sleep infinity): the build room for Audacity.
# A ppc64 room (/tmp/r) with everything from our frozen Debian set, in which g++ is the PC's own cross compiler: the real ppc64 one would run through the emulator, some ten times slower.
set -e; export QEMU_CPU=power7 LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; R=/tmp/r; mkdir -p $R; c() { chroot $R "$@"; }
[ -d $R/usr ] || tar xf /work/build/rootfs-base.tar --exclude='./dev/*' --exclude='./usr/lib/libreoffice' --exclude='./usr/lib/firefox' --exclude='./usr/share/doc' -C $R
for m in proc sys dev; do mountpoint -q $R/$m || mount --rbind /$m $R/$m; done; rm -f $R/etc/resolv.conf; cat /etc/resolv.conf > $R/etc/resolv.conf
rm -f $R/etc/apt/sources.list $R/etc/apt/sources.list.d/*; cp /work/overlay/etc/apt/sources.list.d/anodizedos.sources $R/etc/apt/sources.list.d/; mkdir -p $R/var/cache/apt/archives $R/b /work/build/audacity/devcache
cp -n /work/build/devcache/*.deb /work/build/audacity/devcache/*.deb $R/var/cache/apt/archives/ 2>/dev/null || :
rm -rf $R/b/*; cp /work/build/audacity/bron/audacity_* $R/b/; c apt-get update -qq
(cd $R/b; dpkg-source --no-check -x audacity_*.dsc bron | tail -1); c apt-get install -y -qq --no-install-recommends build-essential; c sh -c "cd /b && apt-get build-dep -y -qq --no-install-recommends ./bron"; cp -n $R/var/cache/apt/archives/*.deb /work/build/audacity/devcache/ || :
# the PC's compiler in the room: its loader and libraries under their own names, the compiler under /pc
mkdir -p $R/pc; mountpoint -q $R/pc || mount --bind / $R/pc; mkdir -p $R/lib64 $R/usr/lib/gcc-cross $R/usr/libexec/gcc-cross
ln -sfn /pc/usr/lib64/ld-linux-x86-64.so.2 $R/usr/lib64/ld-linux-x86-64.so.2; for l in lib/x86_64-linux-gnu lib/gcc-cross/powerpc64-linux-gnu libexec/gcc-cross/powerpc64-linux-gnu powerpc64-linux-gnu; do [ -e $R/usr/$l ] || ln -sfn /pc/usr/$l $R/usr/$l; done
powerpc64-linux-gnu-g++ -dumpfullversion; c g++ -dumpfullversion; echo "ROOM READY $SECONDS s"
