#!/bin/bash
# dhewm3.sh: the Doom 3 engine (dhewm3, GPL-3) for the G5, cross-built -> build/doom3/out. Needs the game files of the original Doom 3 (2004) or its free demo; those are not part of AnodizedOS.
# Runs in the build container; the G5's headers and libraries come from the browser's sysroot.
set -e; S=/tmp/sys; W=/work/build/doom3; mkdir -p $S/debs ${UIT:-$W/out}
{ apt-get -qq update; apt-get -qq install -y --no-install-recommends cmake ninja-build; } >/tmp/apt.log 2>&1 || { tail -5 /tmp/apt.log; exit 1; }
# the headers and libraries that were collected for the browser, and beside them the development files of SDL2, OpenAL and curl
cp -a /work/build/ffsrc/sysroot/. $S/; D=http://snapshot.debian.org/archive/debian-ports/20261224T003423Z
if ! ls $W/debs/*.deb >/dev/null 2>&1; then mkdir -p $W/debs; for a in ppc64 all; do curl -sfL $D/dists/sid/main/binary-$a/Packages.xz | xz -dc; done > /tmp/P
  for p in libsdl2-dev libsdl2-2.0-0 libopenal-dev libopenal1 libcurl4-openssl-dev libcurl4t64 libsndio7.0 libsndio-dev; do u=$(awk -v p=$p '/^Package:/{f=($2==p)} f&&/^Filename/{print $2; exit}' /tmp/P); [ -z "$u" ] && echo "not there: $p" || curl -sfL -o $W/debs/$p.deb $D/$u; done; fi
for d in $W/debs/*.deb; do dpkg-deb -x $d $S; done; ls $W/debs | wc -l
cat > /tmp/g5.cmake <<P
set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR ppc64)
set(CMAKE_C_COMPILER powerpc64-linux-gnu-gcc)
set(CMAKE_CXX_COMPILER powerpc64-linux-gnu-g++)
set(CMAKE_SYSROOT $S)
set(CMAKE_FIND_ROOT_PATH $S)
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
P
export PKG_CONFIG_SYSROOT_DIR=$S PKG_CONFIG_LIBDIR=$S/usr/lib/powerpc64-linux-gnu/pkgconfig:$S/usr/share/pkgconfig
# id Software's own AltiVec work for the Mac, translated for today's compiler; on a copy of the source
B=/tmp/bron; cp -r $W/dhewm3 $B; for p in altivec meten overlap; do patch -s -p1 -d $B < /work/src/dhewm3-$p.patch; done
F="-mcpu=970 -mtune=970 -maltivec -O3 -fno-strict-aliasing"; rm -rf /tmp/b; cmake -G Ninja -S $B/neo -B /tmp/b -DCMAKE_TOOLCHAIN_FILE=/tmp/g5.cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS="$F" -DCMAKE_CXX_FLAGS="$F" -DCMAKE_C_FLAGS_RELEASE=-DNDEBUG -DCMAKE_CXX_FLAGS_RELEASE=-DNDEBUG -DSDL2=ON -DD3XP=ON -DREPRODUCIBLE_BUILD=ON | tail -25
ninja -C /tmp/b -j${J:-4} > /tmp/ninja.log 2>&1 || { grep -m8 -A6 "error:" /tmp/ninja.log || tail -20 /tmp/ninja.log; exit 1; }
for f in dhewm3 base.so d3xp.so; do powerpc64-linux-gnu-strip -o ${UIT:-$W/out}/$f /tmp/b/$f; done; ls -la ${UIT:-$W/out}; powerpc64-linux-gnu-readelf -d ${UIT:-$W/out}/dhewm3 | grep NEEDED
