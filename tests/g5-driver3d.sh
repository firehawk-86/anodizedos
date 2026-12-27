#!/bin/bash
# g5-driver3d.sh 2d|3d: on the running G5 (started with safe graphics) load the new radeon.ko, start the desktop with 3D, then watch the card for 40 s. Nothing is written to the stick. Output: g5info/3d/driver-HHMM.txt
cd ~/Work/poweros; w=${1:-3d}; o=g5info/3d/driver-$w-$(date +%H%M).txt; G=tests/g5ssh
$G 'cat > /tmp/radeon.ko' < ${KO:-src/linux-7.3.10/drivers/gpu/drm/radeon/radeon.ko}; $G 'cat > /tmp/kijk3d; chmod +x /tmp/kijk3d' < build/kijk3d; $G 'cat > /tmp/d.sh' < tests/driver3d.sh
{ $G 'sync; mount | grep medium | cut -c1-70; sudo timeout 45 bash /tmp/d.sh '$w' 2>&1 | grep -viE "DDC:|Encoders|Connector|HPD"'
for i in 1 2 3; do sleep 6; timeout 10 $G 'uptime; sudo /tmp/kijk3d | head -1; sudo dmesg | grep -iE "lockup|stall|RBBM|reset|3D engine|\*ERROR" | tail -4 | cut -c1-150' || echo "no answer"; done
timeout 15 $G 'pgrep -a Xorg | cut -c1-80; sudo grep -iE "glamor|DRI|renderer|\(EE\)" /var/log/Xorg.0.log | tail -12 | cut -c1-140; sudo dmesg > /tmp/dm.txt; wc -l /tmp/dm.txt'; } 2>&1 | tee $o; timeout 15 $G 'cat /tmp/dm.txt' > ${o%.txt}-dmesg.txt; echo "saved $o"
