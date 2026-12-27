#!/bin/bash
# put the current overlay in the running VM, themes with the menu bar css, and restart the panel
cd ~/Work/poweros; tar c -C overlay --owner=0 --group=0 usr/share/icons/hicolor usr/share/anodizedos usr/local usr/share/applications usr/lib/anodizedos etc/fastfetch etc/xdg etc/skel usr/share/plymouth etc/systemd | tests/vssh 'sudo tar x -C / --no-same-owner 2>&1 | head -3
for m in Light Dark; do for d in /usr/share/themes/WhiteSur-$m*/gtk-3.0/gtk.css; do grep -q "AnodizedOS menu bar" $d || sudo sh -c "cat /usr/share/anodizedos/css/$m.css >> $d"; done; done
for d in /usr/share/themes/WhiteSur-*/gtk-3.0/gtk-dark.css; do grep -q "AnodizedOS menu bar" $d || sudo sh -c "cat /usr/share/anodizedos/css/Dark.css >> $d"; done
sudo gtk-update-icon-cache -q -f /usr/share/icons/hicolor; sudo update-desktop-database -q; cp -r /etc/skel/.config/. ~/.config/
export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus; xfce4-panel -q; pkill -x xfconfd; sleep 1; rm -f ~/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-{panel,desktop}.xml; rm -rf ~/.config/xfce4/panel; mkdir -p ~/.config/xfce4; cp -r /etc/xdg/xfce4/panel ~/.config/xfce4/ ; (setsid xfce4-panel >/dev/null 2>&1 &); xfdesktop --reload; echo pushed'
