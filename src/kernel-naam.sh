#!/bin/bash
# kernel-naam.sh: the kernel of kernel-schermuit.sh, same source and settings, with the name of the system: 7.3.10-anodizedos (fastfetch and uname show it).
# Built in its own copy build/linux-anodizedos -> build/kernel-anodizedos (package). LOCALVERSION= keeps the "+" away that the kernel adds inside a git folder. Run on the PC from anywhere.
cd "$(dirname "$0")/.."; [ -d build/linux-anodizedos ] || cp -a --reflink=auto build/linux-schermuit build/linux-anodizedos
nice -n 12 podman run --rm --cpus 7 --name pwr-kernelnaam -v $PWD:/work localhost/poweros-build bash -c 'set -e; export ARCH=powerpc CROSS_COMPILE=powerpc64-linux-gnu- KBUILD_BUILD_USER=anodizedos KBUILD_BUILD_HOST=anodizedos LOCALVERSION= DEB_BUILD_PROFILES=pkg.linux-upstream.nokernelheaders; cd /work/build/linux-anodizedos
cp .config /tmp/oud; ./scripts/config --set-str LOCALVERSION -anodizedos; make -s olddefconfig; echo "settings that differ:"; diff /tmp/oud .config || :
make -j7 bindeb-pkg KDEB_PKGVERSION=7.3.10-1anodizedos1 KDEB_COMPRESS=zstd DPKG_FLAGS=-d; O=/work/build/kernel-anodizedos; mkdir -p $O; mv -f /work/build/linux-image-7.3.10-anodizedos_*.deb $O/; ls -la $O'
