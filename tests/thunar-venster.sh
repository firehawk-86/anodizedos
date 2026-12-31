#!/bin/bash
# thunar-venster.sh VM [BINARY]   does a closed window of Files really go away? In a running emulator with an installed system and the test account logged in:
# opens a folder, adds files while the status bar is being filled, closes the window, and then adds files again. A window that stayed behind writes one message for every file. BINARY: another thunar, already in the emulator. About 50 s.
cd "$(dirname "$0")/.."; P=$HOME/Work/poweros; export VM=$1 VU=$(cut -d: -f1 $P/tests/testaccount); B=${2:-/usr/bin/thunar}
$P/tests/vssh 'cat > /tmp/tv.sh' <<'S'
export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; B=$1; L=/tmp/tv.log; D=/tmp/tv-map; rm -rf $D; mkdir $D; for i in $(seq 600); do : > $D/f$i; done
pgrep -x xfce4-panel >/dev/null || { echo 'nobody is logged in on the desktop'; exit 1; }; $B --quit 2>/dev/null; sleep 1; pkill -x -i thunar; sleep 1; setsid $B --daemon > $L 2>&1 & sleep 5; P=$(pgrep -x -i thunar | head -1); m() { awk '/^VmRSS/{printf "%d MB",$2/1024}' /proc/$P/status; }; n() { grep -c "assertion" $L; }
echo "$B, before: $(m), $(n) messages"
for r in 1 2; do $B $D 2>/dev/null & sleep 4; for i in $(seq 20); do : > $D/n$r-$i; sleep 0.0$((5 + i % 5)); done; xdotool search --name "tv-map" | while read w; do xdotool getwindowname $w | grep -q tv-map && wmctrl -i -c $w; done; sleep 1.5; done
sleep 2; a=$(n); for i in $(seq 8); do : > $D/na-$i; sleep .4; done; sleep 1; b=$(n); sleep 4; c=$(n)
echo "2 windows closed: $(m); messages until then $a, after 8 new files $b, 4 s later without new files $c"; grep -oE "(CRITICAL|WARNING).*" $L | sed 's# \*\*: [0-9:.]*##' | cut -c1-110 | sort | uniq -c | sort -rn | head -5; windows=$(wmctrl -l | grep -c tv-map); echo "windows still open: $windows"; rm -rf $D
S
timeout 100 $P/tests/vssh "bash /tmp/tv.sh $B"
