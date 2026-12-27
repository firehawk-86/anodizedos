# kexec-snel.sh EXTRA: start /tmp/vmlinux-snel with the initrd of the running stick, without power-off (runs on the G5 or in the emulator)
set -e; A="$(sed 's/BOOT_IMAGE=[^ ]* //' /proc/cmdline) $*"; I=$(ls /run/live/medium/live/initrd.img /boot/initrd.img-* 2>/dev/null | head -1); [ -e /tmp/initrd-nieuw ] && I=/tmp/initrd-nieuw
sudo kexec -l --no-checks /tmp/vmlinux-snel --initrd="$I" --append="$A" && cat /sys/kernel/kexec_loaded && echo "loaded: $A"
sync; sudo sh -c 'nohup setsid sh -c "sleep 2; systemctl stop lightdm; sleep 2; kexec -e" >/dev/null 2>&1 &'
