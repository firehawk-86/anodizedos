#!/bin/bash
# mesa-licht.sh: Mesa's driver library for the ATI X1900 (r300) without LLVM -> build/mesa-licht/libgallium-VERSION.so. Runs in the container poweros-build.
# Debian's libgallium pulls in libLLVM (160 MB) and libz3 (35 MB) for the software drivers and newer cards: 52 MB of private memory in every program with 3D and 2.5 s from the stick at start.
# Same Debian source and version as the package, so it fits the other Mesa files; anodizedos-gpu switches to it when the ATI card works, everything else keeps Debian's.
# mesa-licht.sh nv30: the same for the NVIDIA cards of these Macs (GeForce 6600, 7800, Quadro FX 4500) -> build/mesa-nv30/, with the patches in src/nvidia/mesa. Another card than r300, so another file: the first one stays byte for byte what was tested.
# mesa-licht.sh r600: the same for the Radeon HD cards named in src/mesa/r600/cards -> build/mesa-r600/. Here it is not only the memory: Debian's r600 draws a garbled picture on a big-endian computer, src/mesa/r600/ repairs that.
W=${1:-r300}; BE=; case $W in r300) MAP=mesa-licht GD=r300;; nv30) MAP=mesa-nv30 GD=nouveau;; r600) MAP=mesa-r600 GD=r600;; *) echo "r300, nv30 or r600"; exit 1;; esac
# The ATI library: driver on the second processor, small vertex formats, and compiled with the record of a real game (2026-12-26: Doom 3 19 -> 30 frames per second). LOS=1: without, plain Debian source.
# The record fits these patches and this version only: after a change make a new one, see tests/doom3/snelheid/g5-pgo.sh. With a record that does not fit the build stops.
if [ $W = r300 ] && [ -z "$UIT$LOS" ]; then PATCHES="src/mesa/r300-twee-kernen.patch src/mesa/glthread-overlap.patch src/mesa/r300-hoekpunten.patch"; PROFIEL=src/mesa/profiel-doom3.tgz
 EXTRA="-fprofile-use -fprofile-partial-training -fprofile-correction -Wno-missing-profile -Werror=coverage-mismatch"; LEXTRA="-fprofile-use"; fi
# Radeon HD: the same two speed-ups, and a record of the r600 driver itself (src/mesa/r600/profiel-r600.tgz, Doom 3 on the HD 5770, 2026-12-31, tests/kaart-opname.sh). It too fits these patches only: after a change make a new one, or take it away for the time
# being; then the record of the r300 library is used for the parts of Mesa that both share, and what does not fit is compiled without. The repairs for big-endian go in always, also with LOS=1 or UIT.
# This library is also the driver for film decoding by the card (VA-API, H.264, 4-uvd-big-endian.patch): libva finds it through gl/r600/r600_drv_video.so, see overlay/usr/local/bin/mpv. The record is from before that: the few functions that changed
# are compiled without it, the build names them at the end. More than those of opening and closing the driver: make a new record.
if [ $W = r600 ]; then BE="src/mesa/r600/1-mr47722-big-endian.patch src/mesa/r600/2-undo-c5b79163126.patch src/mesa/r600/3-mr47722-for-26.3.3.patch src/mesa/r600/4-uvd-big-endian.patch src/mesa/r600/5-nv12-bytes.patch"; FILM="-Dgallium-va=enabled -Dvideo-codecs=h264dec"; FILMP="libva-dev libva2 libva-drm2 libva-x11-2"
 if [ -z "$UIT$LOS" ]; then PATCHES="src/mesa/glthread-overlap.patch src/mesa/r600/r600-twee-kernen.patch"; PROFIEL=src/mesa/r600/profiel-r600.tgz; PAST=-Wno-error=coverage-mismatch; [ -e "/work/$PROFIEL" ] || PROFIEL=src/mesa/profiel-doom3.tgz
  EXTRA="-fprofile-use -fprofile-partial-training -fprofile-correction -Wno-missing-profile $PAST"; LEXTRA="-fprofile-use"; fi; fi
set -e; V=26.3.3; MAP=${UIT:-$MAP}; D=/work/build/$MAP; X=/work/build/xsrc; T=powerpc64-linux-gnu; rm -f $D/libgallium-*.so; mkdir -p $D /tmp/m; cd /tmp/m
export DEBIAN_FRONTEND=noninteractive; (apt-get update -qq; apt-get install -y -qq --no-install-recommends meson ninja-build python3-mako python3-yaml python3-packaging pkgconf glslang-tools g++-$T libwayland-bin zstd xz-utils) >/dev/null 2>&1
S=/tmp/m/s; mkdir -p $S; tar xf /work/build/ffsrc/sysroot.tar -C $S; ln -sfn usr/lib $S/lib; [ -e $S/lib64 ] || ln -sfn usr/lib64 $S/lib64
for p in libxcb-dri2-0-dev libxcb-dri3-dev libxcb-present-dev libxcb-sync-dev libxcb-glx0-dev libxcb-randr0-dev libxcb-xfixes0-dev libxcb-shape0-dev libxcb-keysyms1-dev libxshmfence-dev libxxf86vm-dev libglvnd-core-dev libglvnd-dev libudev-dev libxcb-dri2-0 libxcb-dri3-0 libxcb-present0 libxcb-sync1 libxcb-glx0 libxcb-randr0 libxcb-xfixes0 libxcb-shape0 libxcb-keysyms1 libxshmfence1 libxxf86vm1 $FILMP; do
 f=$(awk -v RS= -v p="$p" '$0 ~ "^Package: "p"\n"' /work/build/Packages-sid | sed -n 's/^Filename: //p' | head -1); [ -n "$f" ] || { echo "not found: $p"; continue; }; curl -sfL http://ftp.ports.debian.org/debian-ports/$f -o p.deb && dpkg-deb -x p.deb $S; done
tar xf $X/mesa_$V.orig.tar.xz; cd mesa-$V; tar xf $X/mesa_$V-1.debian.tar.xz; for p in $(grep -v '^#' debian/patches/series); do patch -s -p1 < debian/patches/$p; done
[ $W != nv30 ] || for p in /work/src/nvidia/mesa/*.patch /work/src/mesa/glthread-overlap.patch; do patch -s -p1 < $p; done
for p in $BE $PATCHES; do patch -s -p1 < /work/$p; done   # for a trial: PATCHES="src/mesa/x.patch" UIT=mesa-NAME
# Plain -O2 as Debian uses it, no AltiVec: GCC 16.2 with -O3 -maltivec translates the swizzle loops in nir_lower_vec_to_regs.c wrongly (const[0].xz became .xx), which garbled the whole
# desktop on the real G5 (2026-12-25). tests/shaderproef.sh catches it without the card.
F="'--sysroot=$S','-O2'"; for x in $EXTRA; do F="$F,'$x'"; done   # EXTRA: more compiler options, for a trial
LF=; for x in $LEXTRA; do LF="$LF,'$x'"; done   # the same for the linker
cat > /tmp/m/cross <<C
[binaries]
c='$T-gcc'
cpp='$T-g++'
ar='$T-gcc-ar'
strip='$T-strip'
pkg-config='pkgconf'
[properties]
sys_root='$S'
pkg_config_libdir='$S/usr/lib/$T/pkgconfig:$S/usr/share/pkgconfig'
[built-in options]
c_args=[$F]
cpp_args=[$F]
c_link_args=['--sysroot=$S','-Wl,-O1'$LF]
cpp_link_args=['--sysroot=$S','-Wl,-O1'$LF]
[host_machine]
system='linux'
cpu_family='ppc64'
cpu='ppc64'
endian='big'
C
echo "$V-1" > VERSION   # as debian/rules does: the version is part of the file name
meson setup b --cross-file /tmp/m/cross --buildtype=plain -Dplatforms=x11 -Dgallium-drivers=$GD,softpipe -Dvulkan-drivers= -Dllvm=disabled -Dglx=dri -Degl=enabled -Dgbm=enabled -Dglvnd=enabled -Dgles1=disabled -Dgles2=enabled ${FILM:--Dgallium-va=disabled -Dvideo-codecs=} -Dvalgrind=disabled -Dlibunwind=disabled -Dlmsensors=disabled -Dbuild-tests=false -Db_ndebug=true > $D/meson.log 2>&1 || { tail -15 $D/meson.log; exit 1; }
[ -z "$PROFIEL" ] || tar xzf /work/$PROFIEL -C /   # PROFIEL: record of a run with EXTRA=LEXTRA=-fprofile-generate, for -fprofile-use
nice ninja -C b -j${J:-5} src/gallium/targets/dri/libgallium-$V-1.so > $D/ninja.log 2>&1 || nice ninja -C b -j${J:-5} > $D/ninja.log 2>&1 || { grep -A6 -m3 "error" $D/ninja.log; tail -5 $D/ninja.log; exit 1; }
L=$(find b -name 'libgallium-*.so' | head -1); cp $L $D/heel.so; cp $L $D/${L##*/}; $T-strip --strip-unneeded $D/${L##*/}; ls -la $D; $T-readelf -d $D/${L##*/} | grep -E 'NEEDED|SONAME'
[ $W != r600 ] || { echo "compiled without the record, because they changed:"; grep -oE "(control flow|number of counters in profile data).* function '[A-Za-z0-9_]+'" $D/ninja.log | grep -oE "'[^']+'" | sort -u | tr '\n' ' '; echo; }
