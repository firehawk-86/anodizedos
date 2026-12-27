#!/bin/bash
# g5-lijst.sh: everything we want to know from the real G5 after a start, in one go (about 2 minutes). Shows a few short videos on its screen; stops for nobody: only run it when the user is not using the G5.
# result: g5info/lijst-DATE.txt
cd ~/Work/poweros; G=tests/g5ssh; O=g5info/lijst-$(date +%m%d-%H%M).txt; mkdir -p g5info; C=build/clips
$G 'mkdir -p /tmp/clips' ; F="build/ffmpeg9/test-g5 build/ffmpeg9/test-pgo2 build/gltex"; for j in js-nu js-use; do [ -f build/ffsrc/$j ] && F="$F build/ffsrc/$j"; done
for f in $F; do $G "cat > /tmp/clips/$(basename $f); chmod +x /tmp/clips/$(basename $f)" < $f; done; for f in $C/zwaar.mp4 $C/t720.mp4 tests/snelheid/js.js; do [ -f $f ] && $G "cat > /tmp/clips/$(basename $f)" < $f; done
$G 'bash -s 2>&1' <<'V' | tee $O
export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; cd /tmp/clips
echo "== start"; uptime; tr ' ' '\n' < /proc/cmdline | grep anodizedos; lsmod | grep '^radeon'; sudo dmesg | grep -iE 'lockup|segfault|oops|radeon.*error' | tail -3; systemctl --failed --no-legend; readlink /lib; glxinfo 2>/dev/null | grep -E 'OpenGL (renderer|version)'
echo "== decoder now against trained (seconds of CPU, 1080p 120 pictures)"; TIMEFORMAT='%R s, %U s CPU'; for i in 1 2; do for t in test-g5 test-pgo2; do echo -n "$t: "; { time ./$t -nostdin -v error -threads 2 -i zwaar.mp4 -an -frames:v 120 -f null - >/dev/null; } 2>&1 | tail -1; done; done
for t in test-g5 test-pgo2; do ./$t -nostdin -y -v error -i t720.mp4 -an -frames:v 40 -f framemd5 $t.md5; done; cmp test-g5.md5 test-pgo2.md5 && echo "same pictures"
echo "== JavaScript"; for i in 1 2; do for j in js-nu js-use; do [ -x $j ] && echo "$j $(timeout 40 ./$j js.js 2>&1 | tail -1)"; done; done
echo "== pictures to the 3D card"; timeout 40 ./gltex > gltex.txt 2>&1; head -1 gltex.txt; echo "good $(grep -c good gltex.txt)"; grep WRONG gltex.txt | head -40
echo "== VLC threads in 1080p"; timeout 14 /usr/local/bin/vlc -I dummy --no-audio --no-video-title-show --play-and-exit zwaar.mp4 >/dev/null 2>&1 & sleep 6; top -H -b -n2 -d 4 -w 100 -p $(pgrep -x vlc | head -1) | awk '/^top/{n++} n==2' | sed -n '8,16p'; wait
V
echo "saved: $O"
