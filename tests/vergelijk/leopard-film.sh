#!/bin/sh
# leopard-film.sh FILM: on Leopard, started in a Terminal window (the ssh session has no screen). Plays the film once on the whole screen with PowerVLC,
# default settings, counts pictures that came too late and how busy the two processors were. Result in uit.txt next to it.
cd "$(dirname "$0")" || exit 1; rm -f uit.txt vlc.log; F=$1; [ -n "$F" ] || F=film-1080p30.mp4
{ echo "== PowerVLC $F $(date '+%H:%M:%S')"; uptime; } > bezig.txt
B=$(date +%s); /Applications/PowerVLC.app/Contents/MacOS/PowerVLC -vv --no-color --fullscreen --play-and-exit "$PWD/$F" > vlc.log 2>&1 & P=$!
sleep 8; iostat -n 0 -w 45 -c 2 | tail -1 | awk '{print "processor: user " $1 " system " $2 " idle " $3 " (percent of the whole machine; 45 s of the film)"}' >> bezig.txt
ps -axo pcpu,time,comm | grep -E "VLC|WindowServer" | grep -v grep >> bezig.txt
i=0; while kill -0 $P 2>/dev/null && [ $i -lt 60 ]; do sleep 1; i=$((i+1)); done; [ $i -lt 60 ] || { echo "had to be ended" >> bezig.txt; kill $P; }
{ echo "seconds: $(($(date +%s)-B))"; echo "too late to show: $(grep -c 'too late' vlc.log)"; echo "dropped by the decoder: $(grep -ciE 'dropping frame|late video' vlc.log)"
grep -iE "using vout display module|using video decoder|hardware acceleration|main libvlc error|avcodec.*(threads|altivec)" vlc.log | sort | uniq -c | head -8; } >> bezig.txt; mv bezig.txt uit.txt
