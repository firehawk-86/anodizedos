#!/bin/bash
# speler-formaten.sh tijd|md5 "PROGRAMS" "THREADS" [FILES] (runs on the G5, use speler-op-g5.sh): decoding speed in pictures per second, or one checksum over all pictures, per format. The loop filter is set as in our players (X="-skip_loop_filter noref" is the default for tijd).
cd /tmp/spelers; M=$1 P=$2 T=$3 F=${4:-t720.mp4 dvd.vob xvid720.avi hevc720.mp4 vp9-720.webm}; export TIMEFORMAT=%R
for f in $F; do for p in $P; do for t in $T; do
if [ $M = md5 ]; then s=$(./$p -nostdin -v error -threads $t -i $f -map 0:v -f framemd5 - 2>/dev/null | grep -v '^#'); echo "$f $p $t $(md5sum <<<"$s" | cut -c1-32) $(wc -l <<<"$s") pictures"
else n=$( { time ./$p -nostdin -v error -threads $t ${X--skip_loop_filter noref} -i $f -map 0:v -f null - >/dev/null 2>e.txt || echo FAILED > fout; } 2>&1 ); [ -e fout ] && { rm fout; echo "$f $p $t FAILED: $(head -c 150 e.txt | tr "\n" " ")"; continue; }; a=$(./$p -nostdin -v error -stats -i $f -map 0:v -c copy -f null - 2>&1 | tr '\r' '\n' | grep -o 'frame= *[0-9]*' | tail -1 | tr -dc 0-9); echo "$f $p $t threads: ${n}s, $(awk "BEGIN{printf \"%.1f\", $a/$n}") per second $(head -c 100 e.txt)"; fi; done; done; done
