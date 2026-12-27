# start a bare X server with glamor (no desktop) and draw, step by step, until something hangs
D=$(sudo dmesg | wc -l); chk() { n=$(sudo dmesg | tail -n +$((D+1)) | grep -c 'stalled\|lockup'); echo "$1: lockup messages $n, RBBM $(sudo python3 -c "import sys;sys.path.insert(0,'/tmp');from g5regs import *;print('%08x'%rd(0xe40))")"; [ $n = 0 ]; }
mkdir -p /tmp/leeg; printf 'Section "Device"\n Identifier "r"\n Driver "radeon"\n Option "AccelMethod" "%s"\n Option "Monitor-S-video" "notv"\nEndSection\nSection "Monitor"\n Identifier "notv"\n Option "Ignore" "true"\nEndSection\n' ${1:-glamor} | sudo tee /tmp/x.conf >/dev/null
sudo sh -c 'nohup setsid Xorg :1 vt8 -configdir /tmp/leeg -config /tmp/x.conf -noreset -ac -logfile /tmp/x1.log >/dev/null 2>&1 < /dev/null &'; sleep 6; chk "X started" || exit; export DISPLAY=:1
grep -E 'Accel|glamor|EXA|\(EE\)' /tmp/x1.log | cut -c1-110 | head -8
xsetroot -solid '#2040d0'; sleep 1; chk "solid fill" || exit
xsetroot -bitmap /usr/share/X11/bitmaps/gray 2>/dev/null; xterm -geometry 80x20+100+100 -e 'sleep 60' 2>/dev/null & sleep 3; chk "window with text" || exit
timeout 12 glxinfo -B 2>&1 | grep -E 'renderer|Accelerated'; chk "glxinfo" || exit
timeout 12 glxgears -info 2>/dev/null | grep FPS; chk "glxgears"
