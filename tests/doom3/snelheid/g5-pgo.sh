#!/bin/bash
# pgo.sh: play with the recording driver, stop the game the normal way (F10 = quit), so that the record is written
cd ~/proef/d3; export DISPLAY=:0 ENG=overlap; L=uit-1920.txt; rm -f $L; mkdir -p ~/proef/gcda; export GCOV_PREFIX=$HOME/proef/gcda
(export LD_LIBRARY_PATH=$HOME/proef/pgo1 mesa_glthread=true; X="+set com_speeds 1 +set r_swapLate 1" T=170 ./kaal.sh 1920 1200 > klaar-kaal.txt 2>&1 &); for i in $(seq 1 100); do grep -qa "^frame:" $L 2>/dev/null && break; sleep 1; done; echo "level after $i s"; sleep 20
python3 loop.py 15; ./som.sh $L 60; python3 toets.py F10; for i in $(seq 1 20); do pgrep -x dhewm3 >/dev/null || break; sleep 1; done; echo "stopped after $i s"; pkill -x dhewm3
LD_LIBRARY_PATH=$HOME/proef/pgo1 timeout 60 python3 ~/proef/hoekproef.py | tail -1; find ~/proef/gcda -name "*.gcda" | wc -l; du -sh ~/proef/gcda | cut -f1
