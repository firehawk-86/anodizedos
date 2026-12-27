#!/bin/bash
# ytlang-g5.sh NAME URL SECONDS CLOCK-FROM CLOCK-SECONDS [ENV...]: (on the G5, start it with setsid) plays a YouTube page and counts the pictures on the real screen during a chosen stretch; results in /tmp/kan/r-NAME.txt
cd /tmp/kan; export DISPLAY=:0; n=$1 u=$2 s=$3 a=$4 b=$5; shift 5; [ $# -gt 0 ] && export "$@"
(for i in $(seq 60); do wmctrl -l | grep -q "Anode\$" && break; sleep 1; done; sleep $a; python3 schermklok.py $b Anode 300 > k-$n.txt 2>&1) &
timeout $((s + 60)) python3 -u ytkijk-g5.py "$u" $s 10 > y-$n.txt 2>&1; wait; { echo "== $n $u"; cut -c1-260 y-$n.txt; cat k-$n.txt; echo KLAAR; } > r-$n.txt
