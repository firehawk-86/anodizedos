#!/bin/bash
# video.sh PLAYER: play the colour bars, picture, bar colours, still running?  (PLAYER = mpv | vlc)
cd ~/Work/poweros; V=${VM:-pwr-vm}; case $1 in mpv) C="mpv --loop --no-terminal --geometry=640x360+200+200";; vlc) C="vlc --no-qt-privacy-ask --loop --no-video-title-show";; esac
tests/vssh 'test -s /tmp/b.mp4 || cat > /tmp/b.mp4' < tests/balken.mp4
tests/vssh "export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; set -a; . /etc/environment.d/60-anodizedos.conf; set +a; (setsid $C /tmp/b.mp4 >/tmp/$1.log 2>&1 &); sleep ${W:-14}; pgrep -x $1 >/dev/null && echo '$1 running' || { echo '$1 GONE'; tail -5 /tmp/$1.log; }"
podman exec $V bash /work/tests/shot.sh v-$1; tests/vssh "pkill -x $1; sleep 2; pgrep -x $1 >/dev/null && echo 'did not stop'; true"
