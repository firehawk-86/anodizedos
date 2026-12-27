#!/bin/bash
# rest-schermproef.sh: runs in the EMULATOR (tests/rest-schermuit.sh): normal start, mode changes, screen off and on, output off and on, and at last a pixel clock that is taken away
export DISPLAY=:0; w() { sudo dmesg | grep -c "without vblank"; }
echo "== normal start: failed units $(systemctl --failed --no-legend | wc -l), kernel errors $(sudo dmesg | grep -ciE 'oops|BUG:|atombios stuck|\*ERROR\*'), font caches made again $(ls ~/.cache/fontconfig 2>/dev/null | wc -l)"
for r in 1 2 3; do for m in 1920x1200 1024x768 1280x800; do timeout 9 xrandr --output DVI-0 --mode $m || echo "mode $m FAILED"; done; done; echo "== 9 mode changes, watchdog $(w)"
bash /tmp/aanuit.sh | grep -E "PLL|off|on:|X answers"; echo "== watchdog $(w)"
timeout 9 xrandr --output DVI-0 --off; a=$?; sleep 1; timeout 9 xrandr --output DVI-0 --auto; echo "== output off/on rc $a $?, watchdog $(w)"
[ "$1" = klok ] && { sudo python3 -I /tmp/kill.py; (timeout 5 mousepad >/dev/null 2>&1 &); sleep 4; timeout 5 xset q >/dev/null; echo "== without a clock: X answers rc $?, watchdog $(w)"; bash /tmp/aanuit.sh | grep -E "PLL|X answers" | tail -4; }
