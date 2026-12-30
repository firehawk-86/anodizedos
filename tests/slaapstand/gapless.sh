#!/bin/bash
# gapless.sh [N]: start Gapless N times with a file in the emulator VM (default pwr-sl) and count "Player error"; the sound chain says why (GST_DEBUG=2). About 9 s a start.
cd "$(dirname "$0")/../.."; export VU=$(cut -d: -f1 tests/testaccount) VM=${VM:-pwr-sl}
timeout $((${1:-6} * 12 + 40)) tests/vssh 'cat > /tmp/gl.sh; sh /tmp/gl.sh '${1:-6} <<'S'
export LC_ALL=C.UTF-8 DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus GSK_RENDERER=cairo GST_DEBUG=2 GST_DEBUG_NO_COLOR=1
mkdir -p ~/Music/proef; for f in een twee; do [ -s ~/Music/proef/$f.mp3 ] || ffmpeg -loglevel error -y -f lavfi -i "sine=frequency=$((300 + ${#f} * 50)):duration=40" -b:a 320k ~/Music/proef/$f.mp3; done
fout=0; for i in $(seq $1); do [ $((i % 2)) = 0 ] && f=een || f=twee
 timeout 8 gapless ~/Music/proef/$f.mp3 > /tmp/gl.$i 2>&1; if grep -q "Player error" /tmp/gl.$i; then fout=$((fout + 1)); echo "start $i:"; grep -E "Player error|WARN|ERROR" /tmp/gl.$i | cut -c1-260 | head -6; fi; done
echo "$fout of $1 starts with an error"
S
