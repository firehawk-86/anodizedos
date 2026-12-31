#!/bin/bash
# bouw-foto.sh: only the screenshot program for the G5, into UIT (src/widgets/bouw.sh builds everything). [SOURCE folder, default this tree]
V=$(realpath "${1:-$(dirname "$0")/..}"); U=${UIT:-$V/build/foto}; mkdir -p $U
podman run --rm -v ~/Work/poweros/build:/work/build:ro -v $V/src:/work/src:ro -v $U:/uit localhost/poweros-build bash -c 'sed -n "/^set -e/,/^F=/p" /work/src/widgets/bouw.sh | sed "s#mkdir -p \$L \$O#mkdir -p \$L#" > /tmp/b.sh; grep "src/foto/foto.c" /work/src/widgets/bouw.sh >> /tmp/b.sh; UIT=/uit bash /tmp/b.sh'; ls -la $U
