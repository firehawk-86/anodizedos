#!/bin/bash
# g5-firefox.sh: put our newest Firefox on the running G5 (now) and on its stick (for the next starts). Only touches the live system in memory and the stick's own /live folder.
cd ~/Work/poweros; G=tests/g5ssh; Q=build/poweros-firefox.squashfs; M=$(md5sum < $Q | cut -c1-32)
$G 'pgrep -x firefox >/dev/null && echo "Firefox is running: restart it afterwards"; cat > /tmp/fx.deb && sudo dpkg -i /tmp/fx.deb 2>&1 | tail -1; rm -f /tmp/fx.deb' < build/debs/firefox153_poweros1_ppc64.deb
$G 'L=/run/live/medium/live; sudo mount -o remount,rw /run/live/medium && sudo sh -c "cat > $L/poweros-firefox.new && sync"; [ "$(md5sum < $L/poweros-firefox.new | cut -c1-32)" = '$M' ] && sudo mv $L/poweros-firefox.new $L/poweros-firefox.squashfs && echo "on the stick, checked" || { sudo rm -f $L/poweros-firefox.new; echo "COPY FAILED, removed"; }; sync; sudo mount -o remount,ro /run/live/medium; ls -la $L; df -h /run/live/medium | tail -1' < $Q
