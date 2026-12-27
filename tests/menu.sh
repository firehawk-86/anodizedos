#!/bin/bash
# all own windows and the main programs one by one: picture + is Xorg still the same process?
cd ~/Work/poweros; X=$(tests/vssh 'pgrep -o Xorg' </dev/null); mkdir -p tests/run/ronde; L=${L:-en_US.UTF-8}
while IFS='|' read -r n w c; do [ -n "$n" ] || continue
 tests/vssh "export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 LANG=$L; set -a; . /etc/environment.d/60-anodizedos.conf; set +a; (setsid $c >/tmp/$n.log 2>&1 &); sleep $w" </dev/null; podman exec pwr-vm bash /work/tests/shot.sh $n </dev/null; mv tests/run/$n.png tests/run/ronde/; Y=$(tests/vssh 'pgrep -o Xorg' </dev/null); [ "$X" = "$Y" ] && echo "ok $n" || { echo "X RESTARTED after $n"; X=$Y; sleep 25; }
 tests/vssh "pkill -f '[a]nodizedos-(over|uiterlijk-venster|taal|verbind)'; pkill -x rofi; pkill -x thunar; pkill -x xfce4-settings-; pkill -x btop; true" </dev/null; done
