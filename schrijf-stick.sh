#!/bin/bash
# schrijf-stick.sh IMAGE DEVICE [MODEL] [SERIAL]: write a stick image and read it back. Runs as root (pkexec). ERASES the whole stick.
# Refuses anything that is not a removable USB disk under 64 GB with the expected model name (and serial number, when given).
set -e; I=$1; D=$(realpath "$2"); M=${3:-Transcend}; [ "$(id -u)" = 0 ] || { echo "run as root"; exit 1; }; [ -f "$I" ] && [ -b "$D" ] || { echo "usage: $0 IMAGE DEVICE [MODEL]"; exit 1; }
exec 9>/run/lock/anodizedos-stick; flock -n 9 || { echo "another copy is already writing"; exit 1; }
q() { lsblk -dbno "$1" "$D" | xargs; }; T=$(q TRAN); N=$(q MODEL); B=$(q SIZE); R=$(q TYPE); S=$(stat -c %s "$I")
[ "$T" = usb ] && [ "$R" = disk ] && [[ "$N" == *"$M"* ]] && [ "$B" -lt 64000000000 ] && [ "$B" -ge "$S" ] || { echo "REFUSED: $D is '$N' ($T, $R, $B bytes)"; exit 1; }
[ -z "$4" ] || [ "$(q SERIAL)" = "$4" ] || { echo "REFUSED: serial number is $(q SERIAL), not $4"; exit 1; }
lsblk -lnpo MOUNTPOINTS "$D" | grep -qxE "/|/home|/boot(/efi)?|/efi|\[SWAP\]" && { echo "REFUSED: this system runs from $D, or has its swap there"; exit 1; }
for p in $(lsblk -lnpo NAME "$D" | tail -n +2); do while findmnt -n "$p" >/dev/null; do umount "$p"; done; done
echo "writing $(basename "$I") ($((S/1048576)) MB) to $D, $N"; dd if="$I" of="$D" bs=4M oflag=direct conv=fsync,notrunc status=none; sync; blockdev --flushbufs "$D"
A=$(sha256sum < "$I"); C=$(dd if="$D" bs=4M iflag=direct,count_bytes count="$S" status=none | sha256sum); [ "$A" = "$C" ] && echo "VERIFIED: the stick is identical to the image (the first $((S/1048576)) MB; what was behind that is still there)" || { echo "FAILED: the stick differs from the image"; exit 1; }
