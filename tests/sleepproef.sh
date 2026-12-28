# sleepproef.sh [FOLDER WITH ANOTHER libXi] (in the test Mac, 1280x800, as the user who is logged in): drag three files onto a folder in Thunar. Good = Thunar still runs and all three are in a-map.
# Until 1.0.26 Thunar stopped at the first one (src/bureau/libxi-loslaten.patch).
export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus
[ -n "$1" ] && export LD_LIBRARY_PATH=$1; thunar -q; sleep 1; rm -rf ~/sleep; mkdir -p ~/sleep/a-map; for i in 1 2 3; do echo $i > ~/sleep/b$i.txt; done
thunar ~/sleep > /tmp/thunar.log 2>&1 & p=$!; for i in $(seq 25); do sleep 1; w=$(xdotool search --onlyvisible --class thunar | tail -1); [ -n "$w" ] && break; done; sleep 2; xdotool windowactivate $w windowmove $w 200 120 windowsize $w 800 500; sleep 2; eval $(xdotool getwindowgeometry --shell $w)
grep -m1 -o "/[^ ]*libXi.so[^ ]*" /proc/$p/maps
for i in 1 2 3; do xdotool mousemove 577 226; sleep 0.2; xdotool mousedown 1; for d in 6 20 40 68; do xdotool mousemove_relative -- -$d 0; sleep 0.2; done; sleep 0.4; xdotool mouseup 1; sleep 2; kill -0 $p 2>/dev/null || { echo "drag $i: Thunar is GONE"; break; }; done
kill -0 $p 2>/dev/null && echo "Thunar still runs"; ls -R ~/sleep | tr '\n' ' '; cat /tmp/thunar.log | head -5
