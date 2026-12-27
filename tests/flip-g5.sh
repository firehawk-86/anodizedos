#!/bin/bash
# flip-g5.sh on|off|look: try the page flip repair (src/nvidia/kernel/0005) on the real G5 with a GeForce: only the driver file nouveau.ko and the three scripts that belong to it. Needs the owner's yes each time: "on" and "off" ask for a restart
# afterwards (this script does not restart). "look": what the Mac uses now. The old files are kept in /root/voor-flip.
cd "$(dirname "$0")/.."; K=build/linux-flip/drivers/gpu/drm/nouveau/nouveau.ko; L="usr/local/sbin/anodizedos-gpu usr/local/bin/anodizedos-sessie usr/local/bin/xfwm4"
case $1 in
on) { tar -C overlay -cf - $L; } | tests/g5ssh 'cat > /tmp/f.tar' && zstd -q -19 -c $K | tests/g5ssh 'cat > /tmp/nouveau.ko.zst' && tests/g5ssh 'export PATH=$PATH:/usr/sbin; set -e; M=$(modinfo -n nouveau); case $M in *.zst) ;; *) echo "other name: $M"; exit 1;; esac
  modinfo /tmp/nouveau.ko.zst | grep -q "vermagic: *$(uname -r) " || { echo "made for another kernel"; exit 1; }
  sudo mkdir -p /root/voor-flip; [ -n "$(sudo ls /root/voor-flip)" ] || sudo cp -p $M /usr/local/sbin/anodizedos-gpu /usr/local/bin/anodizedos-sessie /usr/local/bin/xfwm4 /root/voor-flip/
  sudo install -m 644 -o root -g root /tmp/nouveau.ko.zst $M; sudo tar -C / --no-same-owner --no-overwrite-dir -xf /tmp/f.tar; rm /tmp/f.tar /tmp/nouveau.ko.zst; sudo depmod; sync; modinfo -F parm nouveau | grep flip_pitch; echo "ready for a restart"';;
off) tests/g5ssh 'export PATH=$PATH:/usr/sbin; set -e; M=$(modinfo -n nouveau); sudo cp -p /root/voor-flip/${M##*/} $M; sudo cp -p /root/voor-flip/anodizedos-gpu /usr/local/sbin/; sudo cp -p /root/voor-flip/anodizedos-sessie /root/voor-flip/xfwm4 /usr/local/bin/; sudo depmod; sync; echo "old files back, ready for a restart"';;
look) tests/g5ssh 'export PATH=$PATH:/usr/sbin; echo "repair: $(cat /sys/module/nouveau/parameters/flip_pitch 2>/dev/null || echo no)"; grep -E "Page flipping (en|dis)" /var/log/Xorg.0.log; ps -C xfwm4 -o args=; sudo dmesg | grep -iE "nouveau.*(error|fail|fault|unexpected)" | tail -5';;
*) sed -n 2,3p "$0"; exit 1;; esac
