#!/bin/bash
# bouw-btop.sh (in localhost/poweros-build, /work = the project): btop from the Debian source + btop-kaart.patch, cross-built for the G5.
# Only the program goes into Debian's own package (version + poweros1). Result: ${UIT:-build/debs}/btop_poweros1_ppc64.deb. Some 2 minutes.
set -e; export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8; V=1.4.8; D=1; S=http://snapshot.debian.org/archive/debian/20261224T003423Z/pool/main/b/btop; O=${UIT:-/work/build/debs}; mkdir -p /tmp/b $O; cd /tmp/b
command -v powerpc64-linux-gnu-g++ >/dev/null || { apt-get update -qq; apt-get install -y -qq --no-install-recommends g++-powerpc64-linux-gnu make >/tmp/apt.log 2>&1 || { tail -5 /tmp/apt.log; exit 1; }; }; powerpc64-linux-gnu-g++ --version | head -1
F=$(awk -v RS= '/^Package: btop\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://snapshot.debian.org/archive/debian-ports/20261224T003423Z/$F -o btop.deb || curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o btop.deb
curl -sfL $S/btop_$V.orig.tar.gz | tar xz --one-top-level=s --strip-components=1; patch -N -p1 -d s < /work/src/btop/btop-kaart.patch
make -s -C s -j${JOBS:-6} CXX=powerpc64-linux-gnu-g++ CC=powerpc64-linux-gnu-gcc PLATFORM=Linux ARCH=ppc64 GPU_SUPPORT=true INTEL_GPU_SUPPORT=true RSMI_STATIC=false STATIC=false ADDFLAGS="-mcpu=970" VERBOSE=false QUIET=true > /tmp/make.log 2>&1 || { grep -E "error|Error" /tmp/make.log | head; tail -5 /tmp/make.log; exit 1; }
dpkg-deb -R btop.deb p; echo "Debian: $(dpkg-deb -f btop.deb Version), $(stat -c %s p/usr/bin/btop) bytes"; powerpc64-linux-gnu-strip --strip-unneeded -o p/usr/bin/btop s/bin/btop
powerpc64-linux-gnu-readelf -d p/usr/bin/btop | grep -oE 'NEEDED.*|FLAGS.*'; file p/usr/bin/btop | cut -c1-140; powerpc64-linux-gnu-nm -D p/usr/bin/btop | grep -oE 'GLIBCXX_[0-9.]+|GLIBC_[0-9.]+|CXXABI_[0-9.]+' | sort -Vu | tail -4 | tr '\n' ' '; echo
sed -i 's/^\(Version: .*\)$/\1+poweros1/' p/DEBIAN/control; (cd p; find usr -type f | LC_ALL=C sort | xargs -d '\n' md5sum > DEBIAN/md5sums); dpkg-deb --root-owner-group -b p $O/btop_poweros1_ppc64.deb; echo "BTOP DONE $SECONDS s"
