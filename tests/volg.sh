#!/bin/bash
# volg.sh NAME SECONDS: picture every 2 s, keep the ones that differ (tests/run/NAME-*.png)
cd ~/Work/poweros; rm -f tests/run/$1-*.png; e=$((SECONDS+$2)); i=0; l=; while [ $SECONDS -lt $e ]; do podman exec pwr-kaart bash -c "MON=mon-kaart bash /work/tests/shot.sh volg" 2>/dev/null; m=$(md5sum < tests/run/volg.png); [ "$m" = "$l" ] || { l=$m; i=$((i+1)); cp tests/run/volg.png tests/run/$1-$(printf %02d $i).png; }; sleep 1.3; done; ls tests/run/$1-*.png | wc -l
