#!/bin/bash
# g5yuv-bouw.sh: build tests/g5yuv-proef.cc for the G5 with the same compiler and options as SWGL (run in poweros-firefox)
S=/work/build/ffsrc/sysroot; exec clang++ --target=powerpc64-linux-gnu --sysroot=$S --gcc-install-dir=/usr/lib/gcc-cross/powerpc64-linux-gnu/15 -mcpu=970 -maltivec -O2 -Wall -Wno-parentheses -o /work/build/ff153/yuvproef /work/tests/g5yuv-proef.cc -static-libstdc++ -static-libgcc -lm
