#!/bin/bash
# base tar + overlay + themes + kernel -> $OUT/filesystem.squashfs, vmlinux, initrd
set -e; OUT=/work/build/live
export QEMU_CPU=power7 DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
R=/tmp/root; mkdir -p $R $OUT; tar xf /work/build/rootfs-base.tar --exclude='./dev/*' -C $R
cp /etc/resolv.conf $R/etc/resolv.conf.build; rm -f $R/etc/resolv.conf; mv $R/etc/resolv.conf.build $R/etc/resolv.conf
for m in proc sys dev; do mount --rbind /$m $R/$m; done; mount -t tmpfs tmpfs $R/run
cp -a --no-preserve=ownership /work/overlay/. $R/; O=/work/build/themeout
tar x -C $R -f /work/build/talen.tar || echo '!! no translations: run rootfs/talen.sh'   # the base has Dutch and English only; what is installed after this line brings its own (zz-anodizedos)
mkdir -p $R/usr/share/themes $R/usr/share/icons; cp -a --no-preserve=ownership $O/themes/. $R/usr/share/themes/; cp -a --no-preserve=ownership $O/icons/. $R/usr/share/icons/
python3 /work/rootfs/vensterrand.py $R/usr/share/themes   # softer outline of light windows
python3 /work/rootfs/apple-weg.py $R/usr/share/icons; rm -f $R/usr/share/icons/WhiteSur*/icon-theme.cache   # before the caches are made below
rm -f $R/etc/apt/sources.list $R/etc/apt/sources.list.d/0000*; rm -rf $R/opt/extra-debs
mkdir -p $R/var/cache/apt/archives; cp /work/build/aptcache/*.deb $R/var/cache/apt/archives/ 2>/dev/null || :
c() { chroot $R "$@"; }
export DEBIAN_FRONTEND=noninteractive   # and /etc/apt/apt.conf.d/60anodizedos keeps our settings when a package brings its own
mv $R/etc/apt/preferences.d/anodizedos $R/tmp/voorrang   # Debian's GLib and friends are needed first, ours go over them below
EIGENBRON=$R/etc/apt/sources.list.d/anodizedos-eigen.sources; mv $EIGENBRON /tmp/eigen.sources   # our own source is for the installed systems: a build takes our packages from this folder
c apt-get update -qq; c apt-get install -y -qq --no-install-recommends $(grep -v '^#' /work/rootfs/packages-extra.list)
# newer than the frozen Debian set (overlay/etc/apt/sources.list.d), so these go along in our own package source too. tumbler: from 4.21.2 on without e-books, the older one loaded a whole web engine to make small pictures; glibc, mujs, sudo: security repairs (uitgave/repareer.sh)
mkdir -p $R/tmp/mee; cp /work/build/meegeleverd/*.deb $R/tmp/mee/; c sh -c "apt-get install -y -qq --no-install-recommends --allow-downgrades /tmp/mee/*.deb"; rm -rf $R/tmp/mee
# whatever the base has that is older or newer than the frozen set: one date for everything
c apt-get install -y -qq --no-install-recommends --allow-downgrades $(c sh -c 'apt-get -s -o Dpkg::Use-Pty=0 --with-new-pkgs upgrade | sed -n "s/^Inst \([^ ]*\) .*/\1/p"') > /tmp/datum.txt 2>&1 || { echo '!! not everything could go to the frozen date'; tail -20 /tmp/datum.txt; exit 1; }; tail -2 /tmp/datum.txt 
grep -q anodizedos/bash.sh $R/etc/bash.bashrc || printf '\n[ -r /usr/share/anodizedos/bash.sh ] && . /usr/share/anodizedos/bash.sh   # AnodizedOS: prompt and greeting\n' >> $R/etc/bash.bashrc
cp /work/rootfs/thema-uitpakken.py $R/tmp/; c sh -c 'python3 /tmp/thema-uitpakken.py /usr/share/themes/WhiteSur-*'; rm -f $R/tmp/thema-uitpakken.py; [ ! -e $R/usr/share/themes/WhiteSur-Dark/gtk-4.0/gtk.gresource ] || echo '!! GTK 4 theme still packed'
# the script plugin of the boot screen with one repair (src/plymouth-script.sh): the initrd hook zz-anodizedos-klein uses it when it is from the same version as Debian's; before the kernel, which makes the initrd
v=$(sed -n 's/^set -e; V=\([^;]*\); R=\([^;]*\);.*/\1-\2/p' /work/src/plymouth-script.sh); w=$(c dpkg-query -Wf '${Version}' plymouth); [ "$v" = "$w" ] || echo "!! Plymouth: our script plugin is for $v, Debian has $w"
install -D -m 644 /work/build/plymouth/script.so $R/usr/lib/anodizedos/plymouth/script.so; echo "$v" > $R/usr/lib/anodizedos/plymouth/version
cp $(ls -t /work/build/kernel-vlot/linux-image-*.deb | head -1) $R/tmp/k.deb; mkdir -p $R/etc/initramfs-tools/conf.d
printf 'MODULES=list\nCOMPRESS=xz\nRESUME=none\nFSTYPE=ext4\n' > $R/etc/initramfs-tools/conf.d/anodizedos
c plymouth-set-default-theme anodizedos
c dpkg -i /tmp/k.deb; rm $R/tmp/k.deb; K=$(ls $R/lib/modules | tail -1); ls $R/boot; [ -e $R/boot/initrd.img-$K ] || c update-initramfs -c -k $K
ln -sfn boot/vmlinux-$K $R/vmlinux; ln -sfn boot/initrd.img-$K $R/initrd.img; echo "initrd: $(c lsinitramfs /boot/initrd.img-$K | grep -cE 'radeon|nouveau' || :) radeon/nouveau files, $(c lsinitramfs /boot/initrd.img-$K | grep -c plymouth) plymouth files"
cp /work/build/debs/*.deb $R/tmp/
# our GLib, GTK, dock and window manager only fit on the Debian version they were built from: when Debian has moved on, its own stays (rebuild with src/bureau/bouw-*.sh). No apt-mark hold for them: a later update by Debian may replace them, the only loss is speed, and with xfwm4 the focus of new windows
for p in libglib2.0-0t64 libgtk-3-0t64 libplank1 plank xfwm4 xfdesktop4 atril libatrilview3t64 libatrildocument3t64 gapless xserver-xorg-video-nouveau xfce4-appmenu-plugin btop xfce4-pulseaudio-plugin xfce4-notifyd thunar libxi6 libpixman-1-0 libvte-2.91-0; do n=$(dpkg-deb -f /work/build/debs/${p}_poweros1_ppc64.deb Version 2>/dev/null) || continue; v=$(c dpkg-query -W -f '${Version}' $p); m=${n%+poweros*}; m=${m%+anodizedos*}; [ "${m%+b*}" = "${v%+b*}" ] || { echo "!! $p: Debian has $v, ours is $n; rebuild ours"; rm -f $R/tmp/${p}_poweros1_ppc64.deb; }; done
c sh -c "dpkg -i /tmp/*.deb" || { echo '!! the builds of our own did not install'; exit 1; }; rm -f $R/tmp/*.deb; mv $R/tmp/voorrang $R/etc/apt/preferences.d/anodizedos   # from here on Debian cannot put its own over them
# our PDF reader (src/bureau/bouw-atril.sh) has no e-books, so nothing needs this web engine any more (155 MB), nor the formulas of mathjax (46 MB). Epiphany has its own, 6.0
# a second browser (Epiphany) was only a reserve; Anode does it all now, and this saves 175 MB
W=$(for p in epiphany-browser epiphany-browser-data libwebkitgtk-6.0-4 libjavascriptcoregtk-6.0-1; do c dpkg-query -W -f '${Package}\n' $p 2>/dev/null; done); [ -z "$W" ] || c dpkg --purge $W || echo '!! something still needs Epiphany or its parts'
c dpkg --purge libgepub-0.7-0 libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libjs-mathjax fonts-mathjax || echo '!! something still needs webkit 4.1'
W=$(for p in libmanette-0.2-0 libhidapi-hidraw0 libportal-gtk4-1 libportal1 xdg-dbus-proxy bubblewrap libvpx11 libluajit-5.1-2 libluajit-5.1-common libwayland-server0; do c dpkg-query -W -f '${Package}\n' $p 2>/dev/null; done); [ -z "$W" ] || c dpkg --purge $W || echo '!! something still needs the parts of the web engines'
# the password helper of Back In Time is a Python program at every login: only for a backup that has a password
f=$R/etc/xdg/autostart/backintime.desktop; [ -e $f ] && cat > $f <<'D'
[Desktop Entry]
Type=Application
Name=Back In Time Password Cache
Exec=sh -c "grep -qsE 'mode=.*(ssh|encfs|gocryptfs)' ~/.config/backintime/config && exec backintime pw-cache start >/dev/null 2>&1"
NoDisplay=true
D
# Mesa for the ATI cards without LLVM (src/mesa-licht.sh), only when it is from the same version as Debian's; anodizedos-gpu switches the link
G=$R/usr/lib/anodizedos/gl; mkdir -p $G/r300; for l in /work/build/mesa-licht/libgallium-*.so; do n=${l##*/}; [ -e $R/usr/lib/powerpc64-linux-gnu/$n ] || { echo "!! Mesa: $n does not fit Debian's version"; continue; }
 install -m 644 $l $G/r300/$n; ln -sfn ../../powerpc64-linux-gnu/$n $G/$n; done; cp /work/build/mesa-licht/cards $G/r300/cards
for l in /work/build/mesa-nv30/libgallium-*.so; do n=${l##*/}; [ -e $l ] && [ -e $G/r300/$n ] && install -D -m 644 $l $G/nv30/$n; done || :   # the same for NVIDIA (mesa-licht.sh nv30)
# the same for the Radeon HD cards in the list (mesa-licht.sh r600). The list only together with the library: a card that is in it gets the desktop through this library, and Debian's own r600 draws a garbled picture here
for l in /work/build/mesa-r600/libgallium-*.so; do n=${l##*/}; [ -e $l ] || continue; [ -e $G/r300/$n ] || { echo "!! Mesa for the Radeon HD: $n does not fit Debian's version"; continue; }; install -D -m 644 $l $G/r600/$n; ln -sfn $n $G/r600/r600_drv_video.so; install -m 644 /work/src/mesa/r600/cards $G/r600/cards; done
 echo /usr/lib/anodizedos/gl > $R/etc/ld.so.conf.d/00-anodizedos-gl.conf; c ldconfig; c ldconfig -p | grep libgallium
# Firefox's own video library with AltiVec (it does not know the libavcodec 63 of the system)
for f in libavcodec.so.62 libavutil.so.60 libswresample.so.6; do L=$(readlink -f $R/usr/lib/powerpc64-linux-gnu/$f); cp --remove-destination /work/overlay/usr/lib/powerpc64-linux-gnu/$f $R/usr/lib/powerpc64-linux-gnu/$f; done; [ -x $R/usr/bin/login ] || echo "BROKEN login"
c python3 -I /usr/share/anodizedos/licht.py > /tmp/gi.stand && [ "$(wc -w < /tmp/gi.stand)" = 5 ] && install -m644 /tmp/gi.stand $R/usr/share/anodizedos/gi.stand || echo '!! licht.py: our own windows start the slow way'
bash /work/rootfs/omleiden.sh $R /work/overlay || echo '!! omleiden.sh failed'
for m in Light Dark; do for d in $R/usr/share/themes/WhiteSur-$m*/gtk-3.0/gtk.css; do cat $R/usr/share/anodizedos/css/$m.css >> $d; done; done
for d in $R/usr/share/themes/WhiteSur-*/gtk-3.0/gtk-dark.css; do cat $R/usr/share/anodizedos/css/Dark.css >> $d; done   # the bar reads this file in dark mode (its own dark-mode setting)
sed -n 's/^\([^|]*\)|.*/\1 UTF-8/p' /work/overlay/usr/share/anodizedos/talen > $R/etc/locale.gen; for l in $(cut -d. -f1 /work/overlay/usr/share/anodizedos/talen); do I18NPATH=$R/usr/share/i18n localedef --no-archive --big-endian --prefix=$R -i $l -f UTF-8 $l.UTF-8 || echo "BROKEN locale $l"; done & LOC=$!
printf 'LANG=en_US.UTF-8\n' > $R/etc/default/locale; ln -sfn /usr/share/zoneinfo/Europe/Amsterdam $R/etc/localtime; echo Europe/Amsterdam > $R/etc/timezone
c dconf update; c gtk-update-icon-cache -q -f /usr/share/icons/hicolor || :; for i in WhiteSur WhiteSur-light WhiteSur-dark AnodizedOS-light AnodizedOS-dark; do c gtk-update-icon-cache -q -f /usr/share/icons/$i || :; done
# helpers that only clutter the program grid and the search window
for i in plank rofi rofi-theme-selector yad-icon-browser display-im7.q16 mcedit thunar-bulk-rename xfce4-appfinder xfce4-file-manager xfce4-mail-reader xfce4-web-browser xfce4-terminal-emulator xfce4-run xfce4-clipman python3.14 anodizedos-launchpad anodizedos-zoek; do [ -f $R/usr/share/applications/$i.desktop ] && sed '/^NoDisplay=/d; s/^\[Desktop Entry\]$/&\nNoDisplay=true/' $R/usr/share/applications/$i.desktop > $R/usr/local/share/applications/$i.desktop; done
python3 /work/rootfs/namen.py $R || echo '!! namen.py failed'   # plain names, no two the same; Midnight Commander out of the grid
c update-desktop-database -q || :; c fc-cache -f || :
c systemctl enable anodizedos-gpu.service anodizedos-gpufan.service anodizedos-gpudruk.service anodizedos-gpu-ok.timer anodizedos-live.service anodizedos-live-rest.service anodizedos-voorladen.service anodizedos-voorlezen.service anodizedos-updates.timer anodizedos-firewall.service ssh lightdm NetworkManager systemd-timesyncd avahi-daemon bluetooth 2>&1 | grep -v Created || :
c systemctl mask ksmbd.service
# PipeWire switches the optical output off with every start of the sound; keep it on (diverted, so package updates leave it alone)
A=/usr/share/alsa-card-profile/mixer/paths/analog-output.conf.common; c dpkg-divert --local --no-rename --divert $A.debian --add $A; cp $R$A $R$A.debian; sed -i '/^\[Element IEC958\]$/,/^switch/s/^switch = off/switch = on/' $R$A   # kernel file server that ksmbd-tools (pulled in by wsdd2) switches on by itself: nobody asked to share anything
c systemctl disable blueman-mechanism.service smartmontools.service e2scrub_reap.service apt-daily.timer apt-daily-upgrade.timer man-db.timer cups.service cups-browsed.service rpcbind.service 2>/dev/null || :; c systemctl enable cups.socket 2>/dev/null || :
c systemctl disable anodizedos-grow.service 2>/dev/null || :; c systemctl set-default graphical.target
c systemctl mask live-config.service systemd-networkd-wait-online.service NetworkManager-wait-online.service 2>/dev/null || :
c sh -c "mkdir -p \$(readlink -f /usr/lib/firefox/distribution)"; ln -sfn /etc/firefox/policies/policies.json $R/usr/lib/firefox/distribution/policies.json
c dpkg --audit; c dpkg -l | awk '/^[hi][^i]/{print "BROKEN",$0}' | grep -v '^BROKEN Desired' | head || :
# everything that is ours becomes three packages, installed in the image itself: from here on a computer can be updated (uitgave/README.md)
mv /tmp/eigen.sources $EIGENBRON
V=$(cat /work/uitgave/versie); mkdir -p /work/build/uitgave/debs; python3 -I /work/uitgave/pakket.py $R /work/build/uitgave/debs $V "$(sed -n 's#^URIs:.*/\(20[0-9TZ]*\)$#\1#p' $R/etc/apt/sources.list.d/anodizedos.sources)" && {
 L=$(ls -t /work/build/uitgave/debs/anodizedos-look_*_all.deb | head -1); M=$(ls -t /work/build/uitgave/debs/anodizedos-team_*_all.deb | head -1); cp $L $M /work/build/uitgave/debs/anodizedos-system_${V}_ppc64.deb $R/tmp/; c env ANODIZEDOS_IMAGE=1 sh -c 'dpkg --force-unsafe-io -i /tmp/anodizedos-look_*.deb /tmp/anodizedos-team_*.deb /tmp/anodizedos-system_*.deb' || echo '!! our own packages did not install'; rm -f $R/tmp/anodizedos-*.deb; } || echo '!! uitgave/pakket.py failed'
rm -f $R/etc/ssl/private/ssl-cert-snakeoil.key $R/etc/ssl/certs/ssl-cert-snakeoil.pem; find $R/etc/ssl/certs -xtype l -delete   # the installer makes a certificate and key for every computer
rm -f $R/etc/ssh/ssh_host_* $R/etc/resolv.conf; ln -s /run/NetworkManager/resolv.conf $R/etc/resolv.conf; : > $R/etc/machine-id; rm -rf $R/var/cache/apt/*.bin $R/var/cache/apt/archives/*.deb $R/var/lib/apt/lists/*_* $R/tmp/* $R/var/log/*.log $R/root/.cache
wait $LOC; ls -d $R/usr/lib/locale/*/ | wc -l; umount -l $R/run $R/dev $R/sys $R/proc
# all caches are fresh: without these stamps systemd runs ldconfig at every live start (24 s from USB on a real G5)
# and the other things a live start did again every time: home folder, font caches, console; plus the order of the files on the stick
bash /work/rootfs/start-klaar.sh $R
# Last of all, after every package that may have made the start file again. The firmware of the Mac reads the stick at 0.35 MB per second, so every MB of kernel and start file costs 3 s. The kernel file loses its ELF table of names (6 MB that neither the
# boot loader nor the kernel reads; the kernel's own list is inside; packages made after src/kernel-kaal.sh come without it already), and the start file is packed again with xz's PowerPC filter (1 MB less).
# On a disk inside the Mac the installer packs that file with zstd instead (anodizedos-initrd-pak).
powerpc64-linux-gnu-strip --strip-all $R/boot/vmlinux-$K; python3 -I /work/overlay/usr/local/sbin/anodizedos-initrd-pak xz $R/boot/initrd.img-$K; python3 -I /work/overlay/usr/local/sbin/anodizedos-initrd-pak keur $R/boot/initrd.img-$K || { echo "!! the start file is not good"; exit 1; }
du -sh $R | cut -f1; cp -L $R/vmlinux $OUT/vmlinux; cp -L $R/initrd.img $OUT/initrd.img; c() { :; }
chroot $R dpkg-query -W -f '${Installed-Size}\t${Package}\n' 2>/dev/null | sort -rn | head -12
# public system and, with the owner's files laid over it, the private one
mkdir -p /tmp/m /work/build/live-prive; cp $OUT/vmlinux $OUT/initrd.img /work/build/live-prive/; bash /work/rootfs/prive-boom.sh $R /tmp/m
sq() { rm -f $2; mksquashfs $1 $2 -comp ${COMP:-zstd} -b 256K -noappend -quiet -no-progress -processors 6 -sort /tmp/start-sort.txt -e LEESMIJ.txt; }
sq $R $OUT/filesystem.squashfs & q=$!; sq /tmp/m /work/build/live-prive/filesystem.squashfs & wait $! && wait $q || { echo "!! mksquashfs failed"; exit 1; }; ls -la $OUT /work/build/live-prive
