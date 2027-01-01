#!/bin/bash
# kaart-opname.sh [FOLDER]: (on the G5, about 2 to 3 minutes) Doom 3 with the recording r600 library, left the normal way (F9 is bound to quit here; F10 is the settings window) so that the record is written; result ~/proef/kaart/gcda.tgz, for -fprofile-use
export DISPLAY=:0 XAUTHORITY=$HOME/.Xauthority XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus ENG=overlap; K=~/proef/kaart; F=${1:-gl-opname}
pgrep -x "ioquake3|dhewm3|mpv" && { echo "something is running already"; exit 1; }; xset s reset; rm -rf $K/gcda; mkdir -p $K/gcda; export GCOV_PREFIX=$K/gcda; cd ~/proef/d3; L=uit-1920.txt; rm -f $L
O="+set com_machineSpec 2 +set image_useCompression 1 +set image_usePrecompressedTextures 1 +set image_useNormalCompression 0 +set r_shadows 1 +set r_gammaInShader 1 +set r_fillWindowAlphaChan -1 +set r_useSoftParticles 0 +set image_anisotropy 1"
(export LD_LIBRARY_PATH=$K/$F mesa_glthread=true; X="+set com_speeds 1 +set r_swapLate 1 $O +bind F9 quit" T=230 ./kaal.sh 1920 1200 > $K/klaar-opname.txt 2>&1 &); for i in $(seq 1 140); do grep -qa "^frame:" $L 2>/dev/null && break; sleep 1; done; echo "level after $i s"; sleep 15
python3 loop.py 25; echo "$(grep -ac '^frame:.*all:' $L) pictures"; python3 $K/toets.py F9; for i in $(seq 1 25); do pgrep -x dhewm3 >/dev/null || break; sleep 1; done; echo "stopped after $i s"; pkill -x dhewm3 && echo "had to be stopped"
find $K/gcda -name "*.gcda" | wc -l; tar czf $K/gcda.tgz -C $K/gcda .; ls -la $K/gcda.tgz | cut -c24-; echo OPNAME-KLAAR
