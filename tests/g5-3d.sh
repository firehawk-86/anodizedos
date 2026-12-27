#!/bin/bash
# on the live G5: switch from the firmware screen to the native radeon driver
systemctl stop lightdm; sleep 1; echo "anodizedos-test: loading radeon" > /dev/kmsg; sync
modprobe radeon; echo "modprobe exit $?"; udevadm settle -t 10
ls -d /sys/bus/pci/drivers/radeon/0* 2>/dev/null; for c in /sys/class/drm/card*-*; do echo "$(basename $c): $(cat $c/status) $(head -1 $c/modes)"; done
