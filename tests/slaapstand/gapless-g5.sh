#!/bin/bash
# gapless-g5.sh [N]: (on the G5) start Gapless N times, each time with another song than the last one, and count "Player error". Silent files, own settings and own bus in /tmp/gl: nothing of the owner changes.
while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; T=/tmp/gl; rm -rf $T; mkdir -p $T/{c,d,k,muziek}; pgrep -x "gapless|firefox" && { echo "a program is open: not now"; exit 1; }
for f in een twee; do ffmpeg -loglevel error -y -f lavfi -i anullsrc=r=44100:cl=stereo -t 40 -metadata title=$f -b:a 320k $T/muziek/$f.mp3; done; echo "XDG_MUSIC_DIR=\"$T/muziek\"" > $T/c/user-dirs.dirs
export XDG_CONFIG_HOME=$T/c XDG_DATA_HOME=$T/d XDG_CACHE_HOME=$T/k GST_DEBUG=2 GST_DEBUG_NO_COLOR=1 N=${1:-12} T
dbus-run-session -- bash -c 'fout=0; for i in $(seq $N); do [ $((i % 2)) = 0 ] && f=een || f=twee; timeout 4.5 gapless $T/muziek/$f.mp3 > $T/uit.$i 2>&1; grep -q "Player error" $T/uit.$i && { fout=$((fout+1)); echo "start $i:"; grep -E "Player error|WARN|ERROR" $T/uit.$i | cut -c1-240 | head -7; }; done; echo "$fout of $N starts with an error; last song remembered: $(gsettings get com.github.neithern.g4music recent-music)"'
