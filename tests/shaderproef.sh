#!/bin/bash
# shaderproef.sh [LIBRARY-DIR ...]: does Mesa translate drawing programs rightly? Takes the system from build/live-prive, needs no graphics card (softpipe) and runs under qemu-user on the PC. 10 s.
# Without arguments: the two light Mesas (ATI and NVIDIA) and Debian's, all from the image. Reason: the light Mesa of 2026-12-25 turned const[0].xz into .xx and garbled the whole desktop on the real G5,
# while everything looked fine in the emulator, because that uses another driver.
cd "$(dirname "$(readlink -f "$0")")/.."; S=build/proefsysteem; Q=build/live-prive/filesystem.squashfs; R=$PWD/$S/r; L=usr/lib/powerpc64-linux-gnu; f=0
if [ ! -e $R/$L/libEGL.so.1 ] || [ $Q -nt $S/klaar ]; then mkdir -p $S; rm -rf ./$S/r; podman run --rm -v $PWD:/work localhost/poweros-build unsquashfs -q -n -d /work/$S/r /work/$Q $L usr/lib/python3 usr/lib/python3.14 usr/lib/anodizedos usr/bin usr/share/glvnd usr/lib64 lib lib64 bin etc/ld.so.cache >/dev/null 2>&1; touch $S/klaar; fi
[ $# -gt 0 ] || set -- $R/usr/lib/anodizedos/gl/r300 $R/usr/lib/anodizedos/gl/nv30 $R/$L
for d; do # the processor name 970 hangs in qemu-user; power7 has AltiVec too
 o=$(timeout 60 qemu-ppc64-static -cpu power7 -L $R -E LD_LIBRARY_PATH="$(readlink -f $d):/$L" -E PYTHONHOME=/usr $R/usr/bin/python3 tests/glamorproef-g5.py soft 2>&1); n=$(grep -c ": 0 wrong" <<< "$o")
 [ $n = 9 ] && echo "ok   shaders right (9 of 9) with ${d#$PWD/}" || { echo "FAIL shaders: $n of 9 right with ${d#$PWD/}"; tail -4 <<< "$o" | cut -c1-150; f=1; }; done; exit $f
