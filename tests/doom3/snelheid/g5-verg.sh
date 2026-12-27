#!/bin/bash
# verg.sh NAME ENGINE LIB(- = the system's driver) LATE: the same run for every combination: 8 s at the start view, then the same 14 s of walking; only frames of those parts count
cd ~/proef/d3; export DISPLAY=:0 ENG=$2; L=uit-1920.txt; rm -f $L; [ $3 = - ] || export LD_LIBRARY_PATH=$HOME/proef/$3 mesa_glthread=true
(X="+set com_speeds 1 +set r_swapLate $4" T=110 ./kaal.sh 1920 1200 > klaar-kaal.txt 2>&1 &); for i in $(seq 1 60); do grep -qa "^frame:" $L 2>/dev/null && break; sleep 1; done; sleep 20
n() { grep -ac "^frame:.*all:" $L; }; s() { grep -a "^frame:.*all:" $L | sed -n "$2,$3p" | sed 's/[a-z]*://g' | awk 'NF==5{print $2, $3, $4, $5}' | sort -n | awk -v n="$1" '{a[NR]=$1; s+=$1; g+=$2; f+=$3; b+=$4} END{printf "%-18s %4d frames, average %.1f ms = %.1f fps, middle %d ms, slowest 5%% %d ms (game %.1f front %.1f back %.1f)\n", n, NR, s/NR, 1000*NR/s, a[int(NR/2)], a[int(NR*.95)], g/NR, f/NR, b/NR}'; }
a=$(n); sleep 8; b=$(n); python3 loop.py 14; c=$(n); s "$1 standing" $a $b; s "$1 walking" $b $c; pkill -x dhewm3; sleep 3
