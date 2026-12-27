#!/bin/bash
# pas-toe.sh FFMPEGDIR [SKIP-regex]: applies the PowerVLC series in its own order
set -e; H=$(dirname "$(readlink -f "$0")"); cd "$1"; for n in 0001-ppc ffmpeg-ppc-hpeldsp 0002-ppc 0003-ppc 0004-ppc 0005-ppc 0006-ppc 0007-ppc mpp-0001 mpp-0002 mpp-0003 mpp-0005 mpp-0006 mpp-0008 mpp-0009 mpp-0011 mpp-0015 mpp-0016 mpp-0018 mpp-0019 mpp-0020 mpp-0022 mpp-0023 mpp-0025 mpp-0027 mpp-0028 mpp-0030 mpp-0031 0008-ppc 0009-ppc poweros-0001 poweros-0002 poweros-0003; do
[ -n "$2" ] && echo "$n" | grep -qE "^($2)" && { echo "skip $n"; continue; }; f=$(ls $H/ffmpeg-$n*.patch); patch -p1 -s --no-backup-if-mismatch -N < "$f" || { echo "FAIL $f"; exit 1; }; done; echo "PowerVLC series applied"
