#!/bin/bash
# plymouth-script.sh: the script plugin of the boot screen with one repair -> build/plymouth/script.so. Runs in the container poweros-build (half a minute).
# Our initrd leaves the text plugins out to start faster. Without them there is no console viewer, but the plugin still hides it at the first full redraw: a NULL pointer, and
# plymouthd stops with a memory map on the screen (seen on the real G5 2026-12-25, repeated in the emulator). plymouth-script.patch skips displays without a viewer.
set -e; V=26.134.222; R=3; T=powerpc64-linux-gnu; X=/work/build/xsrc; O=/work/build/plymouth; L=$O/lib; D=$(mktemp -d); cd $D
tar xf $X/plymouth_$V.orig.tar.xz --strip-components=1; tar xf $X/plymouth_$V-$R.debian.tar.xz; for p in $(grep -v '^#' debian/patches/series); do patch -s -p1 < debian/patches/$p; done
patch -s -p1 < /work/src/plymouth-script.patch
# the libraries of the package itself, to link against
mkdir -p $L; cp /work/build/proefsysteem/r/usr/lib/$T/libply*.so.5 $L/; P=/usr/lib/$T/plymouth/
cat > config.h <<C
#pragma once
#define HAVE_UDEV 1
#define PLY_ENABLE_TRACING 1
#define PLYMOUTH_RUNTIME_DIR "/run/plymouth"
#define PLYMOUTH_THEME_PATH "/usr/share/plymouth/themes/"
#define PLYMOUTH_RUNTIME_THEME_PATH "/run/plymouth/themes/"
#define PLYMOUTH_PLUGIN_PATH "$P"
#define PLYMOUTH_POLICY_DIR "/usr/share/plymouth/"
#define PLYMOUTH_CONF_DIR "/etc/plymouth/"
#define PLYMOUTH_TIME_DIRECTORY "/var/lib/plymouth/"
C
tar xf /work/build/ffsrc/sysroot.tar --wildcards --no-anchored 'usr/include/xkbcommon/*'; XKB=$(dirname "$(find . -path '*include/xkbcommon' -type d | head -1)")
S=src/plugins/splash/script; mkdir h; for i in image math plymouth sprite string; do python3 $S/generate_script_string_header.py $S/script-lib-$i.script > h/script-lib-$i.script.h; done
$T-gcc -std=gnu99 -D_GNU_SOURCE -D_FILE_OFFSET_BITS=64 -D_FORTIFY_SOURCE=2 -fstack-protector-strong -O2 -fPIC -shared -Wall -Werror=implicit-function-declaration -I. -Ih -I$XKB -I$S -Isrc -Isrc/libply -Isrc/libply-splash-core -Isrc/libply-splash-graphics \
 '-DPLYMOUTH_LOGO_FILE="/usr/share/plymouth/debian-logo.png"' $S/*.c -o $O/script.so -Wl,-O1 -Wl,--as-needed -Wl,--no-undefined $L/libply-splash-graphics.so.5 $L/libply-splash-core.so.5 $L/libply.so.5 -Wl,--allow-shlib-undefined -lm
$T-strip --strip-unneeded $O/script.so; ls -l $O/script.so; $T-readelf -d $O/script.so | grep NEEDED
