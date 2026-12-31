#!/bin/bash
# kernel-bij.sh OLD NEW: our kernel, one or more small versions further (7.3.10 7.3.11). Takes kernel.org's own patch, checks its checksum, lays it over a copy of our finished source build/linux-vlot-OLD (or linux-vlot)
# (REV=2: the same kernel once more after a change of ours in build/linux-vlot-NEW, a newer package for people who have it)
# (NAAM=anodizedos2: another name for it. Needed for every kernel that goes out to people who have one of the same number: only a new name leaves the one they have as "Previous kernel")
# with everything of ours in it (see kernel-vlot.sh), and builds with the same settings -> build/kernel-vlot (package). The old kernel stays on people's Macs as "Previous kernel". Stops when a piece of the patch does not fit.
set -e; cd "$(dirname "$0")/.."; O=$1; N=$2; REV=${REV:-1}; NAAM=${NAAM:-anodizedos}; [ -n "$N" ] || { sed -n 2,4p "$0"; exit 1; }; R=${O%.*}; [ "$R" = "${N%.*}" ] || { echo "another series: start again from its source"; exit 1; }
D=build/linux-vlot-$N; B=build/linux-vlot-$O; [ -d "$B" ] || B=build/linux-vlot; [ -d "$D" ] || grep -qx "SUBLEVEL = ${O##*.}" $B/Makefile || { echo "$B is not $O"; exit 1; }   # the old source is only needed to make the new one
 H=build/kernel-$N; mkdir -p "$H"; U=https://cdn.kernel.org/pub/linux/kernel/v${O%%.*}.x/incr
if [ ! -d "$D" ]; then
  curl -sf -m 60 -o "$H/sums.asc" $U/sha256sums.asc; cp -a --reflink=auto $B "$D.deel"
  for ((i=${O##*.}; i<${N##*.}; i++)); do p=patch-$R.$i-$((i+1)).xz; [ $i != 0 ] || p=patch-$R.1.xz; [ -s "$H/$p" ] || curl -sf -m 60 -o "$H/$p" $U/$p; (cd "$H"; grep " $p\$" sums.asc | sha256sum -c -); xz -dc "$H/$p" | patch -s -d "$D.deel" -p1 --no-backup-if-mismatch; done
  [ -z "$(find "$D.deel" -name '*.rej' | head -1)" ]; mv "$D.deel" "$D"
fi
cp "$D/.config" "$H/config.oud"
nice -n 12 podman run --rm --cpus ${CPU:-7} --name pwr-kernelbij -v $PWD:/work localhost/poweros-build bash -c "set -e; export ARCH=powerpc CROSS_COMPILE=powerpc64-linux-gnu- KBUILD_BUILD_USER=anodizedos KBUILD_BUILD_HOST=anodizedos LOCALVERSION= DEB_BUILD_PROFILES=pkg.linux-upstream.nokernelheaders; cd /work/$D
scripts/config --set-str LOCALVERSION -$NAAM; make -s olddefconfig; echo 'settings that differ:'; diff /work/$H/config.oud .config || :; make -j${CPU:-7} bindeb-pkg KDEB_PKGVERSION=$N-1anodizedos${REV} KDEB_COMPRESS=zstd DPKG_FLAGS=-d; bash /work/src/kernel-kaal.sh /work/build/linux-image-$N-${NAAM}_$N-1anodizedos${REV}_ppc64.deb; mv -f /work/build/linux-image-$N-${NAAM}_$N-1anodizedos${REV}_ppc64.deb /work/build/kernel-vlot/; rm -f /work/build/linux-libc-dev_$N-*.deb /work/build/linux-upstream_$N-*"
ls -la build/kernel-vlot/linux-image-$N-*
