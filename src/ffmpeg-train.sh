#!/bin/bash
# ffmpeg-train.sh FFMPEGDIR: let the compiler use the counters in src/ffmpeg-training for the H.264 files (see the README there); run it before configure/make
T=$(dirname "$(readlink -f "$0")")/ffmpeg-training; M=$1/libavcodec/Makefile; grep -q poweros-training $M && exit 0; { echo; echo "# poweros-training"; for f in $T/*.gcda; do echo "\$(SUBDIR)$(basename $f .gcda).o: CFLAGS += -fprofile-use=$f -fprofile-partial-training -Wno-missing-profile -Wno-coverage-mismatch"; done; } >> $M; echo "training for $(ls $T/*.gcda | wc -l) files"
