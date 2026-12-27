#!/bin/bash
# runs in the live system (emulator or G5): when was what ready (seconds since the kernel started), and how much was read by then
sudo journalctl -b -o short-monotonic --no-pager 2>/dev/null | awk "/console-setup.service|anodizedos-live.service|AnodizedOS live user/ {print substr(\$0,1,110)}" | head -6
b=$(awk '/btime/{print $2}' /proc/stat); for n in Xorg xfce4-session xfwm4 xfdesktop plank xfce4-panel; do p=$(pgrep -o -x $n) && echo "$n started at $(awk -v h=$(getconf CLK_TCK) '{print $22/h}' /proc/$p/stat) s"; done
systemd-analyze; systemd-analyze blame --no-pager | head -8; echo "read from the disk so far: $(awk '$3=="sda"{print int($6/2048)}' /proc/diskstats) MB at $(cut -d' ' -f1 /proc/uptime) s"
ls -la ~/.cache/fontconfig 2>/dev/null | wc -l
