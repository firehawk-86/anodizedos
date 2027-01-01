#!/bin/bash
# kaart-doom.sh NAME LIB [LIB2...]: (on the G5, about 100 s for each) the walk of doom28.sh with a library folder of ~/proef/kaart; own result files, those of the X1950 in ~/proef/d3 stay as they were
export DISPLAY=:0 XAUTHORITY=$HOME/.Xauthority XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus; K=~/proef/kaart; N=$1; shift
pgrep -x "ioquake3|dhewm3|mpv" && { echo "something is running already"; exit 1; }; xset s reset
sed -e "s#foto28#$K/foto-$N#g; s#> klaar-28.txt#> $K/klaar-$N.txt#; s#cp \$L log-28.txt#cp \$L $K/frames-$N.txt#; s#rm -f $K/foto-$N/\*#rm -f $K/foto-$N/*.jpg#" ~/proef/d3/doom28.sh > $K/loop-$N.sh
# BEST=1: the highest settings of the game (Ultra: no compressed pictures, anisotropy 8); BEST=2: also 4x anti-aliasing
[ -z "$BEST" ] || sed -i 's#com_machineSpec 2#com_machineSpec 3#; s#image_useCompression 1#image_useCompression 0#; s#image_usePrecompressedTextures 1#image_usePrecompressedTextures 0#; s#image_anisotropy 1#image_anisotropy 8#' $K/loop-$N.sh
[ "$BEST" != 2 ] || sed -i 's#+set image_anisotropy 8#+set image_anisotropy 8 +set r_multiSamples 4#' $K/loop-$N.sh
for l in "$@"; do echo "== $l"; LD_LIBRARY_PATH=$K/$l bash $K/loop-$N.sh; grep -a "^frame:.*all:" $K/frames-$N.txt | tail -500 | sed 's/[a-z]*://g' | awk 'NF==5{g+=$3;r+=$4;b+=$5;n++} END{printf "game %.1f front %.1f back %.1f ms\n",g/n,r/n,b/n}'; strings $K/klaar-$N.txt | grep -m1 GL_RENDERER; done; echo KLAAR
