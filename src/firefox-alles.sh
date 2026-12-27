#!/bin/bash
# firefox-alles.sh LOG: build, package and put in the deb; run on the PC from ~/Work/poweros
cd "$(dirname "$0")/.."; s=$SECONDS; nice -n 12 podman run --rm --name pwr-firefox -v $PWD:/work -e JOBS=13 localhost/poweros-firefox bash -c 'set -o pipefail; bash /work/src/firefox-cross.sh build && bash /work/src/firefox-cross.sh package' > $1 2>&1; r=$?; echo "exit $r after $((SECONDS-s)) s"
grep -nE ' error: |error\[E|error:|undefined reference|\*\*\* \[' $1 | head -8 | cut -c1-260; ls -la build/ffsrc/obj/powerpc64-unknown-linux-gnu/release/build/swgl-*/out/*gl.o build/ffsrc/obj/dist/firefox/libxul.so; [ $r = 0 ] || exit $r
nice -n 12 podman run --rm -v $PWD:/work localhost/poweros-build bash /work/src/firefox-pack.sh
