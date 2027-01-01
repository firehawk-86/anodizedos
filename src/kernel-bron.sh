#!/bin/bash
# kernel-bron.sh FOLDER [ARCHIVE]: the source of the kernel in our images, from nothing: kernel.org's own 7.3.11 (checked against its list of checksums) with all our patches in the right order, and our settings. ARCHIVE: a linux-7.3.11.tar.xz that you have already.
# Then, on a PC with a cross compiler (container/Containerfile): make -C FOLDER ARCH=powerpc CROSS_COMPILE=powerpc64-linux-gnu- olddefconfig bindeb-pkg KDEB_PKGVERSION=7.3.11-1anodizedos1
# Checked on 2026-12-31: exactly the folder our kernel 7.3.11-anodizedos7 was built from (tests/kernelbron.sh).
set -e; cd "$(dirname "$0")"; V=7.3.11; T=$1; A=$2; [ -n "$T" ] && [ ! -e "$T" ] || { sed -n 2,3p "$0"; exit 1; }; mkdir -p "$T"
if [ -z "$A" ]; then U=https://cdn.kernel.org/pub/linux/kernel/v${V%%.*}.x; A=$T/linux-$V.tar.xz; curl -sSfL -o "$A" $U/linux-$V.tar.xz; echo "$(curl -sSfL $U/sha256sums.asc | sed -n "s/  linux-$V.tar.xz\$//p")  $A" | sha256sum -c -; WEG=$A; fi
tar xf "$A" -C "$T" --strip-components=1; [ -z "$WEG" ] || rm "$WEG"
for p in kernel-g5.patch kernel-{paar,sata,voorrang}.patch nvidia/kernel/*.patch kernel-{omdraaien,x1950,x1950-motor,sluimer,radeonhd,uvd,leegslot,x16}.patch hfs-2048/hfs-2048.patch; do patch -s -p1 -d "$T" --no-backup-if-mismatch < "$p" || { echo "does not fit: $p"; exit 1; }; done
cp kernel-g5.config "$T/.config"; echo "ready: $T"
