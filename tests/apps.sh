#!/bin/bash
# start programs of the base system under user-mode emulation on a virtual screen and take pictures
R=/tmp/r; mkdir $R; tar xf /work/build/rootfs-base.tar --exclude='./dev/*' -C $R; for m in proc sys dev; do mount --rbind /$m $R/$m; done; cp /etc/resolv.conf $R/etc/resolv.conf 2>/dev/null; cp -a /work/overlay/etc/firefox $R/etc/
apt-get install -y -qq --no-install-recommends xvfb x11-utils >/dev/null 2>&1 || { apt-get update -qq; apt-get install -y -qq --no-install-recommends xvfb x11-utils >/dev/null 2>&1; }
export QEMU_CPU=power7 HOME=/root LIBGL_ALWAYS_SOFTWARE=1 LC_ALL=C.UTF-8; chroot $R sh -c 'for c in "btop --version" "fastfetch --version" "mpv --version" "firefox --version" "cvlc --version" "ffmpeg -version"; do printf "%s -> " "$c"; timeout 40 $c 2>&1 | head -1; done'
