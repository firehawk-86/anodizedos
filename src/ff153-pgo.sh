#!/bin/bash
# ff153-pgo.sh STEP...: Firefox 153 ESR trained with a recording of real use (profile guided optimisation). Everything stays in build/ff153pgo; build/ff153 is only read.
#   src      source folder = build/ff153/basis + src/ff153-eigen.patch, -glx-kaart, -wr-mengpagina, -soepel and -pgo.patch (run it again after a change in ff153-eigen.patch; only changed files are touched)
#   gen      the counting Firefox (slow, only for recording) -> build/ff153pgo/obj-gen/dist/firefox
#   opname   only shows how to record (needs the G5 or an emulator and somebody to watch it) -> build/ff153pgo/opname/NAME.tar.zst or .tar.gz
#   profiel  add up the recordings -> build/ff153pgo/prof and build/ff153pgo/profiel.tar.xz (keep that file: it is all a later build needs)
#   bouw     the trained Firefox -> build/ff153pgo/obj/dist/firefox
#   pak      .deb -> build/ff153pgo/deb/firefox153_poweros1_ppc64.deb
# New patches, same recording:  src/ff153-pgo.sh src bouw pak
# Patches that are not in ff153-eigen.patch yet: EXTRA="$(ls $PWD/build/js153/js-*.patch)" src/ff153-pgo.sh src bouw pak   (full paths; every later src step needs the same EXTRA)
# W=/full/path uses another folder than build/ff153pgo (for a trial version next to the good one).
# The container sees build/ff153pgo as /work/build/ff153, so ff153-cross.sh and ff153-pack.sh work unchanged and the names in the recording stay right.
set -e; P=$(cd "$(dirname "$0")/.." && pwd); W=${W:-$P/build/ff153pgo}; mkdir -p $W/{obj,obj-gen,prof,deb,opname}; export JOBS=${JOBS:-8}
doos() { local obj=$1; shift; nice -n 15 podman run --rm --name pwr-pgo -v $P:/work -v $W:/work/build/ff153 -v $W/$obj:/work/build/ff153/obj -v $W/deb:/work/build/debs -e JOBS -e LLVM_PROFDATA=/work/build/ff153/geen-profdata "$@"; }
printf '#!/bin/sh\nexit 1\n' > $W/geen-profdata; chmod +x $W/geen-profdata   # configure must not try to make a link order file out of the Rust recording
for s in "$@"; do echo "== $s $(date +%T)"; case $s in
src) rm -rf $W/src.n; cp -a --reflink=auto $P/build/ff153/basis $W/src.n; for p in $P/src/ff153-eigen.patch $P/src/ff153-glx-kaart.patch $P/src/ff153-wr-mengpagina.patch $P/src/ff153-soepel.patch $EXTRA $P/src/ff153-pgo.patch; do patch -d $W/src.n -p1 -s --no-backup-if-mismatch < $p; done; python3 $P/src/anode/zet.py $W/src.n; mkdir -p $W/src; rsync -rlpc --delete --out-format='%n' $W/src.n/ $W/src/ | head -40; rm -rf $W/src.n;;
gen) for a in build package; do doos obj-gen -e MOZ_PROFILE_GENERATE=${RUST-cross} localhost/poweros-firefox bash /work/src/ff153-cross.sh $a; done;;
opname) cat <<'E'
Emulator:  tests/pgo/pak.sh (kit), tests/pgo/vm.sh (start), in it /tmp/pgo-w/vmreeks.sh with RONDEN="lokaal:3 mozilla:2 ..."; the results are in /tmp/pgo-d/NAME.tar.gz
Real G5:   tests/pgo/g5.sh zet pgo-g5.squashfs; tests/pgo/g5reeks.sh "NAME:LIST:SECONDS ..."; tests/pgo/g5.sh haal NAME; tests/pgo/g5.sh weg
           One round takes 60 seconds plus its pages: longer than the usual turn of a minute on the shared G5, so agree on it first.
Copy the results to build/ff153pgo/opname (NAME.w3.tar.gz counts three times) and go on with: ff153-pgo.sh profiel
E
;;
profiel) doos obj localhost/poweros-firefox python3 -I /work/src/ff153-pgo-profiel.py; tar -C $W -cJf $W/profiel.tar.xz prof; ls -la $W/profiel.tar.xz;;
bouw) [ "$(ls $W/prof | wc -l)" -gt 100 ] || tar -C $W -xJf $W/profiel.tar.xz; 
  m=$(cd $W/prof && find . -type f | sort | xargs md5sum | md5sum | cut -c1-32)   # make does not see a changed recording: another recording needs an empty object folder
  if [ -e $W/obj/config.status ] && [ "$(cat $W/obj/.opname 2>/dev/null)" != $m ]; then echo "other recording: object folder made empty"; find $W/obj -mindepth 1 -delete; fi; echo $m > $W/obj/.opname; mkdir -p $W/obj/instrumented; cmp -s $W/prof/rust.profdata $W/obj/instrumented/merged.profdata || cp $W/prof/rust.profdata $W/obj/instrumented/merged.profdata
  rm -f $W/obj/.deps/buildid.h.stub $W/obj/toolkit/library/buildid.o $W/obj/toolkit/library/.deps/buildid.cpp.stub $W/obj/browser/app/ApplicationData.o   # one build number in every part: make leaves these alone after a small change, and tests/beeldcheck.sh refuses a mixture
  export MOZ_BUILD_DATE=$(date -u +%Y%m%d%H%M%S)   # the same number for building and packing
  for a in build package; do doos obj -e MOZ_BUILD_DATE -e MOZ_PROFILE_USE=${RUST-cross} localhost/poweros-firefox bash /work/src/ff153-cross.sh $a; done;;
pak) doos obj localhost/poweros-build bash /work/src/ff153-pack.sh;;
*) echo "unknown step $s"; exit 1;; esac; done; echo "KLAAR $(date +%T)"
