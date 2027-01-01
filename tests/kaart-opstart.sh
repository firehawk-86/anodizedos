#!/bin/sh
# kaart-opstart.sh aan [proef|vast] | spoor | leeg | uit : (on the G5, as root, with proef.txt, vast.txt and opstart-inzet.py in the same folder) a start without a monitor on the first graphics card hangs before Linux; with vast it starts (HD5770.md, 2027-01-01).
# Cause, as others found on this model with yaboot: `" screen" output` in Apple's firmware on a card without a monitor. GRUB does that by itself (console.c, "output-device output"), before it reads any disk. The block in the start file gives "screen" another meaning when that card has no monitor.
# aan: puts the block in the start file, keeps the whole partition first. proef also leaves letters in the firmware's variable oem-banner (the Mac does not show it): spoor shows them, leeg wipes them. uit: the partition exactly as it was.
# Only with somebody at the Mac: a mistake in this file stops the start at the firmware. Way back then: Option at the chime and the stick. D=/dev/sdXN: another partition, for a test on the PC
set -e; H=$(cd "$(dirname "$0")" && pwd); K=${K:-/home/${SUDO_USER:-$USER}/proef/kaart}; D=${D:-/dev/sda2}; B=$K/opstart-voor.img; T=$(mktemp -d); export HOME=$T; C=:System:Library:CoreServices; L=$H; [ -e "$L/proef.txt" ] || L=$H/../src/opstartblok
case $1 in
aan) [ ! -e "$B" ] || { echo "already there (kept: $B)"; exit 1; }; [ -s "$L/${2:-proef}.txt" ]; hmount $D > /dev/null; hcopy -r $C:BootX $T/oud; humount; python3 -I "$H/opstart-inzet.py" $T/oud "$L/${2:-proef}.txt" $T/nieuw
  dd if=$D of="$B.deel" bs=1M status=none; cmp $D "$B.deel"; mv "$B.deel" "$B"; sync
  hmount $D > /dev/null; hdel $C:BootX; hcopy -r $T/nieuw $C:BootX; hattrib -t tbxi -c chrp $C:BootX; hattrib -b $C; hls -la $C; hcopy -r $C:BootX $T/na; humount; cmp $T/nieuw $T/na; sync; echo "in the start file: ${2:-proef}";;
spoor) nvram --print-config 2>/dev/null | grep -a "^oem-banner=";;
leeg) nvram --update-config oem-banner=; nvram --print-config 2>/dev/null | grep -a "^oem-banner=";;
uit) [ -e "$B" ]; dd if="$B" of=$D bs=1M conv=fsync status=none; cmp "$B" $D; mv "$B" "$B.terug"; echo "start partition as it was";;
*) sed -n 2,5p "$0"; exit 1;; esac
