#!/bin/bash
# prof3.sh: profile of 5 s at the start view, split per thread (LIB, default the timing driver)
cd ~/proef/d3; export DISPLAY=:0 ENG=overlap; L=uit-1920.txt; rm -f $L; P=$(find ~/proef/perf -path "*bin/perf" -type f | head -1); PL=$(find ~/proef/perf -name "*.so*" -printf "%h\n" | sort -u | paste -sd:)
(export LD_LIBRARY_PATH=$HOME/proef/${LIB:-tijd} mesa_glthread=true; X="+set com_speeds 1 +set r_swapLate 1" T=100 ./kaal.sh 1920 1200 > klaar-kaal.txt 2>&1 &); for i in $(seq 1 50); do grep -qa "^frame:" $L 2>/dev/null && break; sleep 1; done; sleep 18
sudo env LD_LIBRARY_PATH=$PL $P record -q -e cpu-clock -F 999 -a -o p3.data -- sleep 5; sudo chown $USER p3.data; sudo python3 wacht.py | grep -A6 "gl0\|rcs0"; ./som.sh $L 100; pkill -x dhewm3; sleep 1
r() { LD_LIBRARY_PATH=$PL $P report -i p3.data "$@" --stdio 2>/dev/null | grep -v "^#" | grep .; }
r --sort comm | head -8; for c in dhewm3:gl0 dhewm3:rcs0 dhewm3; do echo "== $c"; r --comm $c --sort dso | head -5; r --comm $c --sort dso,sym | head -${N:-26}; done
