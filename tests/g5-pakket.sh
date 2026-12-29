#!/bin/bash
# g5-pakket.sh OUT: everything to bring an installed AnodizedOS from before version 17 to the newest one, over the package route that every later update takes too. Makes OUT/, changes nothing.
# After it, with the owner's yes and Anode closed:  tar c -C OUT . | tests/g5ssh 'mkdir -p /var/tmp/bij && tar x -C /var/tmp/bij && sudo bash /var/tmp/bij/bij.sh'
set -e; cd "$(dirname "$0")/.."; O=$1; mkdir -p $O; bash uitgave/bron.sh $O/bron | tail -1; rm -rf $O/apt; cp -r overlay/etc/apt $O/apt; date +%m%d%H%M > $O/nummer
cat > $O/bij.sh <<'Z'
#!/bin/bash
# as root on the G5. First a copy of every file that can change: bij.sh TERUG puts that back (the new packages stay registered).
cd "$(dirname "$0")"; export LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive; D=$PWD; B=/root/voor-bijwerken-$(cat nummer).tar; L=/root/bijwerken-$(cat nummer).log; exec > >(tee -a $L) 2>&1
[ "$1" = TERUG ] && { tar xf $B -C / && ldconfig && echo "the old files are back"; exit; }
pgrep -x firefox >/dev/null && { echo "Anode is open: close it first, nothing was changed"; exit 1; }
[ "$(df --output=avail -k / | tail -1)" -gt 3000000 ] || { echo "less than 3 GB free, nothing was changed"; exit 1; }
[ -e $B ] || { (cd /; { for d in $D/bron/*.deb; do dpkg-deb -c $d | awk '{print $6}' | sed 's#^\./##'; done; tar tf $D/bron/look.tar 2>/dev/null; echo etc; echo boot/grub/grub.cfg; } | sort -u | while read -r f; do case $f in */) ;; *) [ -f "/$f" ] || [ -L "/$f" ] || [ "$f" = etc ] && echo "$f";; esac; done > /tmp/bij.lst; tar cf $B --ignore-failed-read -T /tmp/bij.lst 2>/dev/null); }; [ -s $B ] || { echo "no copy could be made, nothing was changed"; exit 1; }; ls -la $B
dpkg-query -W > /root/pakketten-voor-$(cat nummer).txt
cp -r apt/. /etc/apt/; for p in firefox xserver-xorg-core mpv; do apt-mark unhold $p >/dev/null 2>&1; done
printf 'Types: deb\nURIs: file:%s/bron/\nSuites: ./\nTrusted: yes\n' "$D" > /etc/apt/sources.list.d/bij.sources; chmod -R a+rX "$D"
O="-y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold -o DPkg::Lock::Timeout=90"; g=0
apt-get -qq update && apt-get -s install anodizedos-system | grep -E "^(Remv|[0-9]+ upgraded)" ; [ -z "$(apt-get -s install anodizedos-system | grep ^Remv)" ] || { echo "it would remove programs: stopped"; rm /etc/apt/sources.list.d/bij.sources; exit 1; }
apt-get $O install anodizedos-system | grep -E "^(Setting up (anodized|linux)|AnodizedOS|start menu)|rror" || :; dpkg-query -W anodizedos-system || g=1
apt-get $O --with-new-pkgs upgrade | grep -E "^([0-9]+ upgraded|AnodizedOS|start menu)|rror"; [ "$(apt-get -s --with-new-pkgs upgrade | grep -c ^Inst)" = 0 ] || g=1
# a later build of the version that was there already: the same number, so apt sees no difference. Lay our own parts down once more
for p in anodizedos-system anodizedos-look anodizedos-team; do v=$(dpkg-query -W -f '${Version}' $p 2>/dev/null) || continue; if grep -qP "^$p\t\Q$v\E$" /root/pakketten-voor-$(cat nummer).txt && ls bron/${p}_*.deb >/dev/null 2>&1; then apt-get $O install --reinstall $p | grep -E "^Setting up|rror"; fi; done
# up to version 21 dpkg left our documents and most translations out, and the rule that brings them comes with this same update: lay the files down once more
[ -e /usr/share/doc/anodizedos/LICENSES.md ] || apt-get $O install --reinstall anodizedos-system >/dev/null; [ -e /usr/share/doc/anodizedos/LICENSES.md ] || g=1
# Web, the second browser that nobody asked for, and the web engine only it used
if dpkg-query -W epiphany-browser >/dev/null 2>&1; then apt-get -s purge epiphany-browser | grep ^Purg | cut -d' ' -f2 | paste -sd' '; apt-get $O purge epiphany-browser epiphany-browser-data >/dev/null; for p in libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 libwebkitgtk-6.0-4 libjavascriptcoregtk-6.0-1; do [ -n "$(apt-get -s purge $p 2>/dev/null | grep ^Purg | grep -v "Purg $p ")" ] || apt-get $O purge $p >/dev/null 2>&1; done; fi
rm /etc/apt/sources.list.d/bij.sources; apt-get -qq update; dpkg --audit; dpkg-query -W anodizedos-system anodizedos-look anodizedos-team xfce4-screensaver backintime-qt mpv firefox; df -h / | tail -1; sync; [ $g = 0 ] && echo READY || echo "NOT COMPLETE, see $L"
Z
bash -n $O/bij.sh; du -sh $O | cut -f1
