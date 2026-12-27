# driver3d.sh 2d|3d (root, on the target): load the new radeon.ko from /tmp (if radeon is not in yet) and start the desktop on it
#   2d = EXA with only the 2D engine, all OpenGL in software; 3d = glamor (everything through the 3D engine)
set -e; w=${1:-3d}; systemctl stop lightdm || :; sleep 2
if ! [ -e /sys/module/radeon ]; then for m in $(modinfo -F depends /tmp/radeon.ko | tr , ' '); do modprobe $m; done; insmod /tmp/radeon.ko modeset=1 tv=0; udevadm settle -t 10; fi
rm -f /var/lib/anodizedos/3d-trying; sed 's/^mode=$(arg anodizedos.gpu)/mode=force/' /usr/local/sbin/anodizedos-gpu > /tmp/pg; sh /tmp/pg; cat /run/anodizedos-gpu; rm -f /etc/X11/Xsession.d/00anodizedos-2d
if [ $w = 2d ]; then
  printf 'Section "OutputClass"\n  Identifier "AnodizedOS radeon"\n  MatchDriver "radeon"\n  Driver "radeon"\n  Option "AccelMethod" "EXA"\n  Option "RenderAccel" "false"\n  Option "DRI3" "false"\nEndSection\n' > /etc/X11/xorg.conf.d/20-anodizedos-gpu.conf
  echo 'export LIBGL_ALWAYS_SOFTWARE=1' > /etc/X11/Xsession.d/00anodizedos-2d
fi
systemctl start lightdm; dmesg | grep -iE 'radeon|3D engine|drm' | tail -40 | cut -c1-150
