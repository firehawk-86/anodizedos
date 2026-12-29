#!/bin/bash
# pixmansnel-g5.sh FOLDER...: drawing speed of pixman on the real G5, the old library and the new ones in turn. Changes nothing there: everything lies in ~/proef/pixman and is taken away again. ASK THE OWNER FIRST.
# FOLDER: folders with libpixman-1.so.0, lowlevel-blt-bench and affine-bench, for example build/debs/pixman-proef/{kaal,nieuw} build/debs256/pixman-proef/nieuw. Three rounds; figures in millions of dots a second, higher is better.
# HIER=1: a dry run on the PC with qemu (only to see that the script works, the figures mean nothing).
cd "$(dirname "$0")/.."; [ $# -ge 2 ] || { sed -n 2,4p "$0"; exit 2; }
if [ -n "$HIER" ]; then g() { bash -c "$1"; }; D=$(mktemp -d); X="qemu-ppc64-static -cpu power7 -L $PWD/build/debs/pixman-proef/sys"; E=":$PWD/build/debs/pixman-proef/sys/lib64"; R=1
else exec 9> "$HOME/Work/poweros/build/g5.lock"; flock -w 600 9 || { echo "the G5 is in use"; exit 1; }; g() { tests/g5ssh "$1"; }; D=proef/pixman; X=; E=; R=3; fi
stand() { echo "$1: $(g 'echo "$(uname -r), load $(cut -d" " -f1-3 /proc/loadavg), $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null) $(cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq 2>/dev/null | paste -sd" ") kHz, up $(cut -d. -f1 /proc/uptime) s"')"; }
stand before; g 'pgrep -x "mpv|cathode|firefox|doom3|dhewm3|cc1plus" >/dev/null && { echo "FAULT a heavy program is open there: not now"; exit 1; }; [ "$(cut -d. -f1 /proc/loadavg)" -lt 1 ] || { echo "FAULT the G5 is busy: not now"; exit 1; }' || [ -n "$HIER" ] || exit 1
n=0; T=$(mktemp -d); for f in "$@"; do n=$((n+1)); mkdir -p $T/$n; cp $f/libpixman-1.so.0 $f/lowlevel-blt-bench $f/affine-bench $T/$n/ || exit 1; echo "$n = $f"; done
tar c -C $T . | g "rm -rf $D; mkdir -p $D; tar x -C $D"; rm -rf $T
g "cd $D || exit 1; m() { i=\$1; shift; if [ -n '$X' ]; then $X -E LD_LIBRARY_PATH=\$PWD/\$i$E \"\$@\"; else LD_LIBRARY_PATH=\$PWD/\$i \"\$@\"; fi 2>&1; }
for r in \$(seq $R); do for i in \$(seq $n); do
for o in over_n_8_8888 src_n_8_8888 over_8888_8888 over_8888_n_8888; do echo \"\$o \$i \$(m \$i ./\$i/lowlevel-blt-bench \$o | grep -oE 'M: *[0-9.]+' | grep -oE '[0-9.]+')\"; done
for s in 0.5 1.5; do for o in src over; do echo \"scale-\$s-\$o \$i \$(m \$i ./\$i/affine-bench -b \$s 0 0 \$s \$o a8r8g8b8 a8r8g8b8 | tail -n 1)\"; done; done; done; done; cd /; cd; rm -rf $D" | awk '{k=$1" "$2; v[k]=v[k]" "$3} END{for(k in v)print k":"v[k]}' | sort
stand after
