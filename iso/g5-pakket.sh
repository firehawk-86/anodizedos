#!/bin/bash
# g5-pakket.sh: put the new package (poweros-update + poweros-firefox) on the stick of the running G5, for its next start. Only touches the stick's own /live folder; every file is read back before it takes the place of the old one. Only after the user's yes.
cd ~/Work/poweros; G=tests/g5ssh; set -o pipefail
$G 'findmnt -no SOURCE,FSTYPE,OPTIONS /run/live/medium; lsblk -dno MODEL,SIZE $(findmnt -no SOURCE /run/live/medium | sed "s/[0-9]*$//"); ls -la /run/live/medium/live; df -m /run/live/medium | tail -1' || exit 1
N=$(( ($(stat -c %s build/poweros-update.squashfs) + $(stat -c %s build/poweros-firefox.squashfs)) / 1048576 + 4 )); F=$($G "df -m --output=avail /run/live/medium | tail -1"); echo "needed $N MB, free $F MB"; [ "$F" -gt "$N" ] || { echo "STOP: not enough room"; exit 1; }
$G 'sudo mount -o remount,rw /run/live/medium' || exit 1
for f in poweros-update poweros-firefox; do M=$(md5sum < build/$f.squashfs | cut -c1-32)
$G "L=/run/live/medium/live; sudo sh -c 'cat > '\$L/$f.new && sync && echo 3 | sudo tee /proc/sys/vm/drop_caches >/dev/null; [ \"\$(md5sum < \$L/$f.new | cut -c1-32)\" = $M ] && { [ $f = poweros-update ] && sudo cp \$L/$f.squashfs \$L/$f.oud; sudo mv \$L/$f.new \$L/$f.squashfs && echo '$f: on the stick, checked'; } || { sudo rm -f \$L/$f.new; echo '$f: COPY FAILED, removed, the old one is still there'; }" < build/$f.squashfs; done
$G 'sync; sudo mount -o remount,ro /run/live/medium; ls -la /run/live/medium/live; df -m /run/live/medium | tail -1'
