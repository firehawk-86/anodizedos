#!/bin/bash
# bouw.sh (in poweros-build): the helper that lets mpv open its window in one piece; result goes into the overlay
set -e; O=/work/overlay/usr/lib/anodizedos/mpv-venster.so; mkdir -p $(dirname $O)
powerpc64-linux-gnu-gcc -O2 -mcpu=970 -Wall -Wextra -shared -fPIC -s -o $O /work/src/mpv-venster/mpv-venster.c -ldl; chmod 644 $O; ls -l $O
