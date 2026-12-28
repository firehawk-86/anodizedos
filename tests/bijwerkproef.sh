#!/bin/bash
# bijwerkproef.sh DISK FOLDER [eerst]: update the system installed on tests/run/DISK.qcow2 from the package source FOLDER (uitgave/bron.sh), like a user would, and say what changed.
# eerst: a system from before version 17, that has no package of ours yet: give it the frozen Debian set and the priorities first.
cd "$(dirname "$0")/.."; D=$1; B=$2; export VU=$(cut -d: -f1 tests/testaccount); W=$(cut -d: -f2 tests/testaccount)
[ "$NIET" = start ] || bash tests/disk.sh $D | tail -2; podman exec ${VM:-pwr-vm} pkill -f http.server; podman exec -d ${VM:-pwr-vm} python3 -m http.server 8099 -d /work/$B >/dev/null
[ "$3" != eerst ] || tar c -C overlay etc/apt | timeout 20 tests/vssh "cat > /tmp/apt.tar; echo '$W' | sudo -S -p '' tar x -C / --no-same-owner -f /tmp/apt.tar; echo '$W' | sudo -S -p '' apt-mark unhold firefox xserver-xorg-core mpv"
{ echo "W='$W'"; cat <<'Z'
s() { echo "$W" | sudo -S -p '' "$@"; }; export LC_ALL=C.UTF-8
printf 'Types: deb\nURIs: http://10.0.2.2:8099/\nSuites: ./\nTrusted: yes\n' > /tmp/p.sources; s cp /tmp/p.sources /etc/apt/sources.list.d/anodizedos-eigen.sources
echo "before: $(uname -r), $(dpkg-query -W -f '${Package} ${Version}  ' anodizedos-system anodizedos-look anodizedos-team firefox 2>/dev/null)"; s sh -c 'echo "# my own change" >> /etc/mpv/mpv.conf'; tail -1 /etc/mpv/mpv.conf; sha256sum /etc/mpv/mpv.conf > /tmp/eigen.sum
rm -f /tmp/eerst.log; t=$(date +%s); s apt-get -qq update 2>&1 | tail -3; dpkg-query -W anodizedos-system >/dev/null 2>&1 || s env DEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confold anodizedos-system > /tmp/eerst.log 2>&1 || { echo FAILED; tail -15 /tmp/eerst.log; }; grep -E "AnodizedOS:|start menu:|^E:|warning|error" /tmp/eerst.log 2>/dev/null
s apt-get -s --with-new-pkgs upgrade | grep -E '^[0-9]+ upgraded'; s /usr/local/sbin/anodizedos-pakket bijwerken 2>&1 | grep -vE '^(PCT|P|%)' | tail -4; echo "took $(( $(date +%s)-t )) s"
echo "after: $(dpkg-query -W -f '${Package} ${Version}  ' anodizedos-system anodizedos-look anodizedos-team firefox 'linux-image*' 2>/dev/null)"; sha256sum -c /tmp/eigen.sum; readlink /vmlinux /vmlinux.old /initrd.img; grep -c menuentry /boot/grub/grub.cfg; dpkg --audit | head; for p in anodizedos-system anodizedos-look anodizedos-team anodizedos-cathode; do dpkg -L $p 2>/dev/null | grep '^/' | while read -r f; do [ -e "$f" ] || [ -L "$f" ] || s test -e "$f" || echo "FAIL left out by the update: $f"; done; done | head; apt-get -s --with-new-pkgs upgrade | grep -E '^[0-9]+ upgraded'; dpkg-divert --list | grep -c anodizedos-system; cat /var/lib/anodizedos/etc.stand | wc -l; ls /usr/share/applications/anodizedos-install.desktop /etc/xdg/autostart/anodizedos-welkom.desktop 2>&1 | grep -v "No such"; df -h / | tail -1
Z
} | timeout ${T:-1500} tests/vssh 'cat > /tmp/bp.sh; bash /tmp/bp.sh; rm /tmp/bp.sh'
