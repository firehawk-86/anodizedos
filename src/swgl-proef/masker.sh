# masker.sh: builds masker.cc for this pc (check) and for the G5 with the compiler of Firefox
cd /work; O=$(ls -d build/ff153/obj/powerpc64-unknown-linux-gnu/release/build/swgl-*/out | head -1); S=build/ff153/src/gfx/wr/swgl/src; F="-std=c++20 -O2 -fno-exceptions -fno-rtti -fno-math-errno -ffast-math -fno-finite-math-only -D_GLIBCXX_USE_CXX11_ABI=0 -Dprivate=public -Isrc/swgl-proef/inc -I$S -I$O -w"
C=$(ls /usr/bin/clang++* | head -1); $C $F -mrecip=none -o src/swgl-proef/masker-pc src/swgl-proef/masker.cc 2>&1 | grep -E "error" | head &
$C --target=powerpc64-linux-gnu --sysroot=/work/build/ffsrc/sysroot -mcpu=970 -maltivec $F -mrecip=none -static -o src/swgl-proef/masker src/swgl-proef/masker.cc 2>&1 | grep -E "error" | head; wait; ls -la src/swgl-proef/masker*
