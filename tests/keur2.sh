#!/bin/bash
# keur2.sh CONTAINER [USER]: second part of keur.sh (together they did not fit in a minute): picture memory, launcher on the desktop, login screen
cd ~/Work/poweros; export VM=$1 VU=${2:-power}
timeout 50 tests/vssh 'DISPLAY=:0 python3 -' < tests/xgeheugen-g5.py | { o=$(cat); n=$(grep -c ' 0 of .* 0 of ' <<< "$o"); [ $n = 8 ] && echo 'good picture memory: 8 of 8 sizes' || echo "FAIL picture memory: $n of 8 sizes: $(head -c 300 <<< "$o")"; }   # what is drawn must come back the same
# the installer on the live desktop must open without Xfce's "untrusted launcher" question (seen by the user on 2026-12-25)
timeout 20 tests/vssh 'f=$(ls ~/Desktop/anodizedos-install.desktop ~/Bureaublad/anodizedos-install.desktop 2>/dev/null | head -1); [ -n "$f" ] || exit 0; export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; m=$(gio info -a metadata::xfce-exe-checksum "$f" | sed -n "s/.*checksum: //p"); [ "$m" = "$(sha256sum < "$f" | cut -d" " -f1)" ] && echo "good launcher: the installer on the desktop is known" || echo "FAIL launcher: Xfce will warn about the installer on the desktop"'
# the login screen must follow the choice: anodizedos-uiterlijk's file of the last user against what LightDM got
timeout 20 tests/vssh 'k=/etc/lightdm/lightdm-gtk-greeter.conf.d/kleur.conf; [ -e $k ] || { echo "no login screen seen yet (automatic login)"; exit 0; }; echo "login screen: $(sed -n s/theme-name=//p $k | xargs), chosen: $(cat ~/.config/anodizedos/uiterlijk 2>/dev/null || echo auto)"'
