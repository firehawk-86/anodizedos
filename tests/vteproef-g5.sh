#!/bin/bash
# vteproef-g5.sh [STEPS]: how much does the terminal draw again for one letter on the real G5, and is the picture right? The library of Debian and ours side by side, whichever is installed; about a minute. ASK THE OWNER FIRST.
# Needs build/debs/vte-proef (src/bureau/proef/vterijen.sh). Draws on screens of its own (Xvfb), so nothing is seen on the real one. Installs nothing: everything lies in ~/proef/vte and is taken away again.
cd "$(dirname "$0")/.."; P=build/debs/vte-proef; [ -x $P/vterijen ] || { echo "first src/bureau/proef/vterijen.sh"; exit 2; }; S=${1:-100}
exec 9> "$HOME/Work/poweros/build/g5.lock"; flock -w 600 9 || { echo "the G5 is in use"; exit 1; }
tar c -C $P . | tests/g5ssh 'rm -rf proef/vte; mkdir -p proef/vte; tar x -C proef/vte' || exit 1
tests/g5ssh "cd proef/vte || exit 1; f=0; dpkg-query -W libvte-2.91-0 libpixman-1-0; ldd ./Xvfb | grep 'not found' && exit 1
een() { ./Xvfb :\$2 -screen 0 1000x700x24 >x\$2.txt 2>&1 & p=\$!; for i in \$(seq 40); do [ -S /tmp/.X11-unix/X\$2 ] && break; sleep .25; done; DISPLAY=:\$2 GDK_BACKEND=x11 NO_AT_BRIDGE=1 LD_LIBRARY_PATH=\$PWD/\$1 timeout 300 ./vterijen \$1 $S 2>f\$2.txt; r=\$?; echo \"\$1: exit \$r\"; [ \$r = 0 ] || tail -5 x\$2.txt f\$2.txt; kill \$p; wait \$p 2>/dev/null; return \$r; }
een oud 7 & a=\$!; een nieuw 8 & b=\$!; wait \$a || f=1; wait \$b || f=1; cd; rm -rf proef/vte; rmdir proef 2>/dev/null; exit \$f" | sort -s -t: -k1,1; e=${PIPESTATUS[0]}; echo "VTE ON THE G5: exit $e, $SECONDS s"; exit $e
