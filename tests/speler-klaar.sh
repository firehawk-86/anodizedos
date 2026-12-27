#!/bin/bash
# speler-klaar.sh [PROGRAM...]: put everything for the player measurements back in the G5's memory (/tmp/spelers) after a restart: profiler, clips, mpv counter script and the named test decoders from build/speler/bin
cd "$(dirname "$0")/.."; tar cf - -C build/speler/perf/u . | zstd -q -T4 | timeout 40 tests/g5ssh 'mkdir -p /tmp/spelers/perf; cd /tmp/spelers/perf; zstd -dq | tar xf -'
tar cf - -C build/speler/clips . -C ../../clips zwaar.mp4 t720.mp4 h264-480.mp4 vp9-480.webm -C ../speler tel.lua mpv4.conf | timeout 40 tests/g5ssh 'tar xf - -C /tmp/spelers'
[ -d build/speler/lib-nieuw ] && tar cf - -C build/speler/lib-nieuw . | zstd -q | timeout 20 tests/g5ssh 'mkdir -p /tmp/spelers/lib; cd /tmp/spelers/lib; zstd -dq | tar xf -'  # new video libraries to compare with those in the system
for p in "$@"; do zstd -qc build/speler/bin/$p | timeout 20 tests/g5ssh "cd /tmp/spelers; zstd -dq > $p; chmod +x $p"; done; timeout 8 tests/g5ssh 'ls /tmp/spelers; free -m | sed -n 2p'
