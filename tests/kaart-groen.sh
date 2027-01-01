#!/bin/sh
# kaart-groen.sh: (on the G5, as root, somebody at the screen) shows the shutdown picture for six seconds without shutting down, and writes down how the card reads it (kaart-kleur.py, in the same folder). Then back to the desktop
# On a console of its own (tty8): X leaves the card first, as it would for any other console, and gets it back at the end
cd "$(dirname "$0")"; U=$PWD/groen.txt; v=$(cat /sys/class/tty/tty0/active); [ "$v" != tty8 ] || exit 1; pgrep -x plymouthd && exit 1; { date; echo "desktop on $v"; python3 -I kaart-kleur.py; } > $U
trap 'plymouth quit 2>/dev/null; sleep .5; chvt ${v#tty}' EXIT; chvt 8; sleep 1; { echo "empty console $(cat /sys/class/tty/tty0/active)"; python3 -I kaart-kleur.py tabel; } >> $U 2>&1
plymouthd --mode=shutdown --tty=/dev/tty8 --debug --debug-file=$PWD/groen-ply.txt; plymouth show-splash; sleep 3
{ echo "shutdown picture on $(cat /sys/class/tty/tty0/active)"; python3 -I kaart-kleur.py tabel; dmesg | tail -3; } >> $U 2>&1; sleep 3
