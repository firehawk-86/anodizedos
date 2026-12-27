#!/bin/bash
# tijd.sh: driver that times its waits; the last 12 s at the start view and 10 s of walking
cd ~/proef/d3; export DISPLAY=:0 ENG=overlap LD_LIBRARY_PATH=$HOME/proef/${LIB:-tijd} mesa_glthread=true; L=uit-1920.txt; rm -f $L
(X="+set com_speeds 1 +set r_swapLate 1" T=110 ./kaal.sh 1920 1200 > klaar-kaal.txt 2>&1 &); for i in $(seq 1 45); do grep -qa "^frame:" $L 2>/dev/null && break; sleep 1; done; echo "level after $i s"; sleep 19
echo "== standing"; grep -a "WACHT" $L | sed 's/.*WACHT/WACHT/' | tail -12; ./som.sh $L 150; python3 loop.py 10; echo "== walking"; grep -a "WACHT" $L | sed 's/.*WACHT/WACHT/' | tail -5; ./som.sh $L 330; xfce4-screenshooter -f -s /tmp/n3.png; pkill -x dhewm3
