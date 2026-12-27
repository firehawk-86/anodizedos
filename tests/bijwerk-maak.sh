#!/bin/bash
# bijwerk-maak.sh OUT: make the update from the installed G5 to the newest private image. Reads the G5 (list of files), writes OUT/ {bestanden.tar, *.deb, zet.sh, lists}. Changes nothing on the G5.
# After it, with the owner's yes:  tar c -C OUT . | tests/g5ssh 'mkdir -p /var/tmp/bij && tar x -C /var/tmp/bij && sudo bash /var/tmp/bij/zet.sh'
set -e; cd ~/Work/poweros; O=$1; mkdir -p $O; Q=build/live-prive/filesystem.squashfs
tests/g5ssh 'cat > /tmp/afdruk.py; sudo nice python3 -I /tmp/afdruk.py / | gzip -1' < tests/afdruk.py > $O/g5.gz & 
podman run --rm -v $PWD:/work:ro --tmpfs /t:size=6g localhost/poweros-build sh -c "unsquashfs -q -n -p 4 -d /t/r /work/$Q >/dev/null 2>&1; python3 -I /work/tests/afdruk.py /t/r | gzip -1" > $O/nieuw.gz & wait
gunzip -f $O/g5.gz $O/nieuw.gz; python3 tests/bijwerk-g5.py $O/g5 $O/nieuw $O
podman run --rm -v $PWD:/work:ro -v $(realpath $O):/o --tmpfs /t:size=6g localhost/poweros-build sh -c "unsquashfs -q -n -p 4 -d /t/r /work/$Q >/dev/null 2>&1; tar c -C /t/r --owner=0 --group=0 --numeric-owner -T /o/bestanden.lst" > $O/bestanden.tar
for p in $(cat $O/pakketten.lst); do case $p in firefox) cp build/debs/firefox153_poweros1_ppc64.deb $O/;; *) cp build/debs/${p}_poweros1_ppc64.deb $O/;; esac; done
cat > $O/zet.sh <<'Z'
#!/bin/bash
# zet.sh: put this update on the installed system (as root). First a copy of every file that changes; zet.sh TERUG puts that back.
cd "$(dirname "$0")"; B=/root/voor-bijwerken-$(cat nummer).tar
[ "$1" = TERUG ] && { tar xf $B -C / && echo "the old files are back"; exit; }
pgrep -x firefox >/dev/null && { echo "Anode is open: close it first, nothing was changed"; exit 1; }
[ -e $B ] || (cd /; tar cf $B --ignore-failed-read -T <(cat "$OLDPWD/bestanden.lst"; dpkg -L firefox xfwm4 | sed 's#^/##' | while read -r f; do [ -f "/$f" ] || [ -L "/$f" ] && echo "$f"; done) 2>/dev/null); [ -s $B ] || { echo "no copy could be made, nothing was changed"; exit 1; }
set -e; tar xf bestanden.tar -C / --no-overwrite-dir; for d in *.deb; do [ -e "$d" ] && dpkg --force-confold -i "$d" 2>&1 < /dev/null | tail -1; done
while read -r f; do rm -f "/$f"; done < weg.lst
# the installer sets these four files to dark when that was chosen; the update has just brought the light ones
[ "$(cat /home/*/.config/anodizedos/uiterlijk 2>/dev/null | head -1)" = donker ] && sed -i 's/WhiteSur-Light/WhiteSur-Dark/g; s/AnodizedOS-Light/AnodizedOS-Dark/g; s/AnodizedOS-light/AnodizedOS-dark/g; s/"dark-mode" type="bool" value="false"/"dark-mode" type="bool" value="true"/' /etc/dconf/db/local.d/00-anodizedos /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/{xsettings,xfwm4,xfce4-panel}.xml || :
gtk-update-icon-cache -qf /usr/share/icons/AnodizedOS-light 2>/dev/null; gtk-update-icon-cache -qf /usr/share/icons/AnodizedOS-dark 2>/dev/null; glib-compile-schemas /usr/share/glib-2.0/schemas 2>/dev/null; update-desktop-database -q 2>/dev/null; dconf update; systemctl daemon-reload; /usr/local/sbin/anodizedos-inlog-kleur || :
sync; ls -la $B; echo READY
Z
date +%m%d%H%M > $O/nummer; bash -n $O/zet.sh; ls -la $O
