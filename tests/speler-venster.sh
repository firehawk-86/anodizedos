#!/bin/bash
# speler-venster.sh FILE SECONDS [mpv options] (on the G5, use speler-op-g5.sh): mpv in a window as the user starts it (environment of the desktop, his own settings); processor time per thread and dropped pictures
F=$1 T=$2; shift 2; cd /tmp/spelers; while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; for e in $EXTRA; do export "$e"; done; L=/tmp/spelers/log-venster.txt; rm -f $L
/usr/local/bin/mpv --length=$T --no-terminal --log-file=$L --script=/tmp/spelers/tel.lua "$@" "$F" >/dev/null 2>&1 </dev/null & p=$!
sleep 4; echo "== $(basename "$F" | cut -c1-12) $* $EXTRA"; top -H -b -d $((T-6)) -n 2 -w 160 | awk '/^top/{k++} k==2 && $9>4{c=$12; for(i=13;i<=NF;i++)c=c"_"$i; printf "%s %s%%, ",c,$9} k==2&&/^%Cpu/{l=$0} END{print ""; print l}'
wait $p; grep -h TEL $L | tail -1 | grep -o "time .*" | cut -c1-200
