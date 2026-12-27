#!/bin/bash
# ff153-patch.sh: make build/ff153/src again from Mozilla's source + the patches of runlevel5/firefox-ppc64 (big-endian series) + our own (src/ff153-eigen.patch)
set -e; cd "$(dirname "$0")/../build/ff153"; [ -d src.orig ] || { mkdir src.orig; tar xf dl/firefox-153.9.0esr.source.tar.xz --strip-components=1 -C src.orig; }
[ ! -e src ] || { echo "build/ff153/src is already there"; exit 1; }; cp -r --reflink=auto src.orig src; cd src; for p in $(cat ../patches/ppc64-series.ppc64be-bundled-nss); do patch -p1 -s --no-backup-if-mismatch < ../patches/$p; done; patch -p1 -s --no-backup-if-mismatch < ../../../src/ff153-eigen.patch
