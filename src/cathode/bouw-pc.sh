#!/bin/bash
# bouw-pc.sh: (in the container pwr-cathode) Cathode for this PC, only for trying it out with proef.sh; the one for the G5 comes from bouw.sh
cd /work/src/cathode; gcc -g -O1 ${EXTRA} -Wall -Wno-misleading-indentation -o /work/build/cathode/${UIT:-cathode-pc} cathode.c raster.c speler.c ontleed.c $(pkg-config --cflags --libs gtk+-3.0 gdk-x11-3.0 x11 gio-unix-2.0 libsoup-3.0 json-glib-1.0) -lm 2>&1 | grep -E "error|warning" | head -30; ls -la /work/build/cathode/${UIT:-cathode-pc}
