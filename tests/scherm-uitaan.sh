#!/bin/bash
# scherm-uitaan.sh [xrandr]: turn the G5's screen off and on again (needs the owner's yes each time) and show whether the picture clock runs before and after
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }; echo "BEFORE $(date +%T)"; tests/speler-beeldklok.sh 9>&-
if [ "$1" = xrandr ]; then C='xrandr --output DVI-0 --off; sleep 3; xrandr --output DVI-0 --auto; sleep 3; xrandr | grep "\*"'; else C='xset dpms force off; sleep 3; xset dpms force on; sleep 2; xset q | grep "Monitor is"'; fi
timeout 20 tests/g5ssh "export DISPLAY=:0; $C; xset -dpms; xset s off" 9>&-; echo "AFTER exit $?"; tests/speler-beeldklok.sh 9>&-; timeout 6 tests/g5ssh 'sudo dmesg | tail -4 | cut -c1-150; uptime' 9>&-; echo DONE
