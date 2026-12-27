#!/bin/bash
# [TOT=45 GEENVOORRANG=1] ytwissel-g5.sh NAME FOLDER URL: (on the G5) plays the page with the Firefox in FOLDER and prints start of the film, pictures and dropped ones
cd /tmp/kan; [ -n "$GEENVOORRANG" ] || sudo prlimit --pid $$ --nice=30:30; export FF=$2/firefox; python3 ytkijk-g5.py "$3" ${SEC:-52} 4 > yt-$1.log 2>&1
echo "$1: $(awk '/film/{for(i=1;i<=NF;i++){if($i=="film")f=$(i+1); if($i=="pictures,"){x=$(i-1);sub(/\+/,"",x);n+=x; d+=$(i+1)}} if(f>0&&!s){s=$1}} END{printf "film runs at %s s, %d pictures, %d dropped (%.1f%%)",s,n,d,n?100*d/n:0}' yt-$1.log)"

grep TOTAL yt-$1.log | sed "s/^/   $1: /"
