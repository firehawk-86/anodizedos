#!/bin/bash
# vrijbios-g5.sh STEP: try our own free video BIOS (src/vrijbios) on the installed G5, over ssh. Restarts nothing itself: every restart is asked first.
#   meet    the next start writes down the registers as the Mac's firmware left them, before radeon loads; then everything is as before (radeon with the usual BIOS file)
#   haal    fetch that list to build/vrijbios-meting/firmware.txt and explain it
#   proef   the next start uses the free BIOS, ONCE: the file is only in memory, and without "goed" within 15 minutes the G5 restarts by itself with the old one
#   goed    the picture is good: no restart by itself
#   kijk    messages of the driver, registers now, compared with build/vrijbios-meting/expected.txt when that exists
#   weg     take away everything this script put there
cd "$(dirname "$0")/.."; M=build/vrijbios-meting; mkdir -p $M; g() { timeout ${T:-20} tests/g5ssh "$@"; }
D=/etc/systemd/system/anodizedos-gpu.service.d; W=/var/lib/vrijbios
zet() { tar c -C src/vrijbios dump_regs.py vbios-1002-7244.bin | g "sudo mkdir -p $W $D && sudo tar x -C $W --no-same-owner"; }
case $1 in
meet) zet; g "sudo tee $W/meet.sh >/dev/null; printf '[Service]\nExecStartPre=-/bin/bash $W/meet.sh\n' | sudo tee $D/vrijbios.conf >/dev/null; sudo systemctl daemon-reload; systemctl cat anodizedos-gpu | grep ExecStart" <<E2
rm -f $D/vrijbios.conf
timeout 10 python3 -I $W/dump_regs.py > $W/firmware.txt 2> $W/firmware.err
sync
E2
;;
haal) g "cat $W/firmware.err >&2; cat $W/firmware.txt" > $M/firmware.txt; grep '^#' $M/firmware.txt;;
proef) zet; g "sudo tee $W/voor.sh >/dev/null; sudo tee $W/wacht.sh >/dev/null; printf '[Service]\nExecStartPre=-/bin/bash $W/voor.sh\n' | sudo tee $D/vrijbios.conf >/dev/null; sudo systemctl daemon-reload; systemctl cat anodizedos-gpu | grep ExecStart" <<E2 2>&1
E2
g "sudo tee $W/voor.sh >/dev/null" <<E2
# the once: the next start knows nothing of this any more
rm -f $D/vrijbios.conf
# only in memory: whatever happens, the disk never holds a BIOS file that the next start could find
mkdir -p /run/fw/radeon; cp $W/vbios-1002-7244.bin /run/fw/radeon/; printf /run/fw > /sys/module/firmware_class/parameters/path; sync
systemd-run --unit=vrijbios-wacht --on-active=900 /bin/bash $W/wacht.sh
E2
g "sudo tee $W/wacht.sh >/dev/null" <<E2
[ -e /run/vrijbios-goed ] && exit
dmesg > $W/dmesg-mislukt.txt; rm -f /var/lib/anodizedos/3d-trying; sync; systemctl reboot; sleep 45; systemctl reboot -f   # the tidy way first: a hard restart costs a disk check of half a minute
E2
g "sudo head -20 $W/voor.sh $W/wacht.sh $D/vrijbios.conf";;
goed) g "sudo touch /run/vrijbios-goed; ls /lib/firmware/radeon/vbios*";;
kijk) g "sudo dmesg" > $M/dmesg.txt; grep -iE "radeon|atom|drm" $M/dmesg.txt | cut -c1-150 | head -60; [ -e $M/expected.txt ] && g "sudo python3 -I $W/dump_regs.py" > $M/na.txt && python3 -I src/vrijbios/dump_regs.py --compare $M/na.txt $M/expected.txt;;
weg) g "sudo rm -rf $W $D/vrijbios.conf /lib/firmware/radeon/vbios-1002-7244.bin; sudo rmdir $D 2>/dev/null; sudo systemctl daemon-reload; sudo systemctl stop vrijbios-wacht.timer 2>/dev/null; ls /lib/firmware/radeon/vbios*";;
*) sed -n 2,9p $0;; esac
