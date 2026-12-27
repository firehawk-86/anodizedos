#!/bin/bash
# runs in the EMULATOR only, started with "modprobe.blacklist=radeon systemd.unit=multi-user.target": put /tmp/radeon.ko in place (KO=1), add the settings in /tmp/etc.tar, start the desktop
D=$(echo /lib/modules/*/kernel/drivers/gpu/drm/radeon); [ -s /tmp/radeon.ko ] && { rm -f $D/radeon.ko.xz; cp /tmp/radeon.ko $D/; depmod -a; }
[ -s /tmp/etc.tar ] && tar xf /tmp/etc.tar -C /
modinfo -n radeon; systemctl start --no-block graphical.target
