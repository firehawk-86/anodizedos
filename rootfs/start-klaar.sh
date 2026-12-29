#!/bin/bash
# start-klaar.sh TREE [home]: make the live system start faster from the stick (measured 2026-12-24). Run in the build container, as the last step on the tree.
# with "home" only the home folder (for the private tree, which has more in /etc/skel). Writes the order for mksquashfs -sort to /tmp/start-sort.txt.
set -e; R=$1; W=$(dirname "$(readlink -f "$0")")
# the live user's home folder is part of the system: 70 MB less to copy from the stick and to keep in memory; files that are the same as in /etc/skel take no room in squashfs
rm -rf $R/home/power; mkdir -p $R/home/power; cp -a $R/etc/skel/. $R/home/power/; chown -R 1000:1000 $R/home/power; chmod 700 $R/home/power; sleep 1; touch $R/home/power/.klaar
if [ "$2" != home ]; then
  # squashfs keeps whole seconds only. A font cache made for a folder with a fraction in its time counts as old in the live system: every start read 451 fonts (124 MB) again
  find $R/usr/share/fonts $R/usr/local/share/fonts -type d -exec sh -c 'for d; do touch -d "@$(stat -c %Y "$d")" "$d"; done' sh {} +; rm -f $R/var/cache/fontconfig/*; chroot $R fc-cache -f
  # console-setup: its cache was older than /etc/default/keyboard, so it was made again at every start (8-10 s)
  chroot $R setupcon --save-only; sleep 1; touch $R/etc/console-setup/cached_*
  chroot $R systemctl disable lm-sensors.service; chroot $R systemctl enable anodizedos-vooruit.service   # there are no sensors for lm-sensors; the files of the start in one go
  rm -f $R/etc/X11/Xresources/x11-common   # one rule for programs of the 1990s, for which X's start ran the C compiler
fi
touch $R/etc/.updated $R/var/.updated   # must stay the last step: otherwise ldconfig runs at every start
K=$(ls $R/usr/lib/modules | sort -V | tail -1)   # the list was made with an older kernel
sed "s|^usr/lib/modules/[^/]*|usr/lib/modules/$K|" $W/start-volgorde.txt | grep -v '[[:space:]\\]' | awk '{print $0" "32767-NR}' > /tmp/start-sort.txt
