#!/bin/bash
# Runs inside the poweros-build container (privileged, rootless). Makes /work/build/rootfs-base.tar
set -e
cd /work/rootfs; mkdir -p /work/build/aptcache
(cd extra-debs && dpkg-scanpackages -m . > Packages)
P=$(grep -v '^#' packages.list | tr '\n' ',' | tr ' ' ',' | sed 's/,,*/,/g;s/^,//;s/,$//')
export QEMU_CPU=power7 DEBIAN_FRONTEND=noninteractive
time mmdebstrap --mode=root --architectures=ppc64 --variant=apt --components=main \
  --aptopt='APT::Install-Recommends "false"' --aptopt='Acquire::Languages "none"' --aptopt='Acquire::Retries "4"' \
  --dpkgopt='path-exclude=/usr/share/doc/*' --dpkgopt='path-include=/usr/share/doc/*/copyright' \
  --dpkgopt='path-exclude=/usr/share/man/*' --dpkgopt='path-include=/usr/share/man/man*' \
  --dpkgopt='path-exclude=/usr/share/locale/*' --dpkgopt='path-include=/usr/share/locale/nl/*' --dpkgopt='path-include=/usr/share/locale/en*' --dpkgopt='path-include=/usr/share/locale/locale.alias' \
  --setup-hook='mkdir -p "$1"/var/cache/apt/archives "$1"/opt/extra-debs; cp -n /work/build/aptcache/*.deb "$1"/var/cache/apt/archives/ 2>/dev/null || :; cp /work/rootfs/extra-debs/* "$1"/opt/extra-debs/' \
  --essential-hook='cp -n "$1"/var/cache/apt/archives/*.deb /work/build/aptcache/ 2>/dev/null || :' \
  --essential-hook='echo "debconf debconf/frontend select Noninteractive" | chroot "$1" debconf-set-selections' \
  --include="$P" \
  --customize-hook='cp -n "$1"/var/cache/apt/archives/*.deb /work/build/aptcache/ 2>/dev/null || :' \
  sid /work/build/rootfs-base.tar \
  "deb [trusted=yes] http://ftp.ports.debian.org/debian-ports sid main" \
  "deb [trusted=yes] http://ftp.ports.debian.org/debian-ports unreleased main" \
  "deb [trusted=yes] copy:/work/rootfs/extra-debs ./"
ls -la /work/build/rootfs-base.tar
