# na.sh: runs as root inside the emulated Mac after the update and the restart; one fact per line, ronde.sh judges them
export LC_ALL=C.UTF-8
echo "kernel $(uname -r)"; echo "newest $(readlink /vmlinux | sed 's/.*vmlinux-//')"
echo "previous $(grep -c 'Previous kernel' /boot/grub/grub.cfg)"
echo "system $(dpkg-query -W -f '${Version}' anodizedos-system)"
echo "state $(timeout 240 systemctl is-system-running --wait)"
echo "failed $(systemctl --failed --no-legend | wc -l)"; systemctl --failed --no-legend
echo "login $(systemctl is-active lightdm)"
echo "audit $(dpkg --audit | wc -l)"
echo "waiting $(apt-get -s --with-new-pkgs upgrade | awk '/^[0-9]+ upgraded/{print $1+$3}')"
echo "missing $(for p in anodizedos-system anodizedos-look anodizedos-cathode; do dpkg -L $p 2>/dev/null | grep '^/' | while read -r f; do [ -e "$f" ] || [ -L "$f" ] || echo "$f"; done; done | wc -l)"
systemd-analyze | head -1
