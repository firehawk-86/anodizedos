# portaal.sh, to be run on a test Mac by a user who is logged in: LibreOffice hears light or dark from our small portal, and hears it again when it changes
export LC_ALL=C.UTF-8 DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus; f=0; D=org.freedesktop.portal.Desktop; O=/org/freedesktop/portal/desktop; K=/org/libreoffice/registry/org.openoffice.Office.Common/Appearance/ApplicationAppearance
lees() { gdbus call --session -d $D -o $O -m org.freedesktop.portal.Settings.Read org.freedesktop.appearance color-scheme | grep -o 'uint32 [0-9]'; }
nu=$(cat ~/.config/anodizedos/actief); [ "$nu" = donker ] && { w=1 a=licht x=0; } || { w=0 a=donker x=1; }; r=$(lees); [ "$r" = "uint32 $w" ] || { echo "FAIL portal: $nu gives $r"; f=1; }
(timeout 14 gdbus monitor --session -d $D > /tmp/portaal.txt 2>&1 &); sleep 1; anodizedos-uiterlijk $a; sleep 3; r=$(lees); [ "$r" = "uint32 $x" ] && grep -q "SettingChanged.*color-scheme.*uint32 $x" /tmp/portaal.txt || { echo "FAIL portal: after $a it says $r, signal: $(tail -1 /tmp/portaal.txt)"; f=1; }
dconf write $K 'int16 2'; anodizedos-uiterlijk $nu; anodizedos-uiterlijk bijwerken start; sleep 2; [ -z "$(dconf read $K)" ] || { echo "FAIL portal: the old choice for LibreOffice is still there"; f=1; }
[ $f = 0 ] && echo "good portal: LibreOffice hears light and dark"; exit $f
