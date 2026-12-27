#!/bin/bash
# shot.sh NAME [monitor command...]: send commands, then take a picture
n=$1; shift; for c in "$@"; do echo "$c" | socat -t1 - unix-connect:/work/tests/run/${MON:-mon} >/dev/null; done
echo "screendump /work/tests/run/$n.ppm" | socat -t1 - unix-connect:/work/tests/run/${MON:-mon} >/dev/null; sleep .7; convert /work/tests/run/$n.ppm /work/tests/run/$n.png; rm -f /work/tests/run/$n.ppm
