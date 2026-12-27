#!/bin/bash
# g5.sh zet [SQUASHFS] | ronde NAME LIST [SECONDS] | haal NAME | weg     the same recording on the real G5, one short turn at a time under the shared lock
#   zet = kit to /tmp (memory) and mount it; ronde = one start of the counting Firefox with the pages of LIST; haal = fetch the counters -> build/ff153pgo/opname/NAME.tar.zst and empty them; weg = clean up
cd "$(dirname "$0")/../.."; beurt() { exec 9>build/g5.lock; flock -w ${WACHT:-280} 9 || { echo "no turn"; exit 1; }; for i in 1 2 3 4 5 6; do timeout 9 tests/g5ssh 'pgrep -x "firefox|mpv|vlc|firefox-esr" >/dev/null || pgrep -f "[/]usr/lib/firefox/firefox" >/dev/null' 9>&- || return 0; sleep 5; done; echo "a program of the owner is running, not now"; exit 1; }
[ $1 = ronde ] && [ -e build/ff153pgo/pauze ] && { echo "paused (build/ff153pgo/pauze)"; exit 3; }   # no new rounds as long as this file exists
case $1 in
zet) beurt; timeout 250 tests/g5ssh 'sudo umount /tmp/pgo-m 2>/dev/null; cat > /tmp/pgo.sq; mkdir -p /tmp/pgo-m /tmp/pgo-w /tmp/pgo; sudo mount -t squashfs -o ro,loop /tmp/pgo.sq /tmp/pgo-m; ls /tmp/pgo-m; df -h /tmp | tail -1; free -m | sed -n 2p' 9>&- < build/ff153pgo/${2:-pgo.squashfs};;
ronde) beurt; VAN=$SECONDS; tar cf - -C tests/pgo ronde.py $(basename $3) | timeout 9 tests/g5ssh 'mkdir -p /tmp/pgo-w; tar xf - -C /tmp/pgo-w' 9>&-; timeout ${DUUR:-60} tests/g5ssh "cd /tmp/pgo-w; $ENVX exec timeout -s TERM $((${DUUR:-60}-8)) python3 ronde.py $2 $(basename $3) ${4:-45}" 9>&-; echo "turn: $((SECONDS-VAN)) s";;
haal) beurt; timeout 55 tests/g5ssh 'cd /tmp && tar cf - pgo | zstd -q -1 -T2' 9>&- > build/ff153pgo/opname/$2.tar.zst.n; zstd -t -q build/ff153pgo/opname/$2.tar.zst.n && mv build/ff153pgo/opname/$2.tar.zst.n build/ff153pgo/opname/$2.tar.zst && timeout 20 tests/g5ssh 'find /tmp/pgo -type f -delete; free -m | sed -n 2p' 9>&-; ls -la build/ff153pgo/opname/$2.tar.zst;;
weg) beurt; timeout 30 tests/g5ssh 'sudo umount /tmp/pgo-m; rm -rf /tmp/pgo.sq /tmp/pgo-w /tmp/pgo; free -m | sed -n 2p' 9>&-;;
esac
