#!/bin/bash
# keur.sh CONTAINER [USER]: is everything of the newest version really in this running system? (live or installed)
cd ~/Work/poweros; export VM=$1 VU=${2:-power}; w() { md5sum < $1 | cut -c1-8; }
# what must be in it comes from our own packages, not from a list here
podman run --rm -v $PWD:/work:ro localhost/poweros-build bash -c 'd() { dpkg-deb --fsys-tarfile /work/build/debs/$1_poweros1_ppc64.deb | tar xO --wildcards "./usr/lib/$2" | md5sum | cut -c1-8; }; P=powerpc64-linux-gnu; echo "want: xul $(d firefox153 firefox/libxul.so)"; echo "want: glib $(d libglib2.0-0t64 "$P/libglib-2.0.so.0.*") gtk $(d libgtk-3-0t64 "$P/libgtk-3.so.0.*") plank $(d libplank1 "$P/libplank.so.1.*") xfwm4 $(dpkg-deb --fsys-tarfile /work/build/debs/xfwm4_poweros1_ppc64.deb | tar xO ./usr/bin/xfwm4 | md5sum | cut -c1-8)"'
echo "want: video $(w overlay/usr/lib/poweros-video/libavcodec.so.63) ff-video $(w overlay/usr/lib/powerpc64-linux-gnu/libavcodec.so.62)"
timeout 55 tests/vssh 'bash -s' <<'V'
# the device manager must come to rest: something that keeps making events (a mount tried again and again) lets the installer wait for ever
udevadm settle -t 12 && echo "devices: at rest" || echo "FAIL devices: never at rest"; echo "mounts refused: $(sudo journalctl -b -q --no-pager | grep -c 'mount.nfs: ')"
m() { md5sum < $1 | cut -c1-8; }; L=/usr/lib/powerpc64-linux-gnu
echo "have: xul $(m /usr/lib/firefox/libxul.so) video $(m /usr/lib/poweros-video/libavcodec.so.63) ff-video $(m $L/libavcodec.so.62)"
echo "have: glib $(m $L/libglib-2.0.so.0) gtk $(m $L/libgtk-3.so.0) plank $(m $L/libplank.so.1) xfwm4 $(m /usr/bin/xfwm4)"; ls ~/.mozilla/firefox/*/chrome/userContent.css; grep -c legacyUserProfileCustomizations /etc/firefox/policies/policies.json; for p in plank xfwm4 xfce4-panel; do ps -o comm=,pcpu=,rss= -C $p; done
echo "kernel $(uname -r), state $(systemctl is-system-running), root $(findmnt -no SOURCE,FSTYPE / | xargs), radeon $(lsmod | grep -c '^radeon')"; systemctl --failed --no-legend
ls -la /lib /bin | cut -c1-10,40-; ls -l /usr/bin/login | cut -c1-60; systemctl show getty@tty1 -p NRestarts -p ActiveState | xargs
R=$(/usr/sbin/modinfo -F filename radeon); echo "3D driver: $R $( (case $R in *.zst) zstd -qdc "$R";; *) xz -dc "$R";; esac) </dev/null 2>/dev/null | md5sum | cut -c1-8)"; tr " " "\n" < /proc/cmdline | grep -E "radeon|libata|panic|anodizedos" | xargs
ls ~/.mozilla/firefox | xargs; du -sm ~/.mozilla | cut -f1; ls ~/.mozilla/firefox/*/storage/default 2>/dev/null | head -3; ldd /usr/bin/mpv | grep -oE 'liblua[^ ]*' | head -1; apt-mark showhold | xargs
echo "own windows: $(python3 -I /usr/share/anodizedos/licht.py | cmp -s - /usr/share/anodizedos/gi.stand && echo light start || echo "FAIL slow start, PyGObject differs"), docks $(pgrep -xc plank) (want 1), programs that are no package in the list: $(python3 - <<P
import runpy, sys
m = runpy.run_path("/usr/local/bin/anodizedos-programmas", run_name="proef"); r = []; m["GLib"].idle_add = lambda f, er: r.append(er)
class F: vul = None; tip = []
f = F(); m["W"].kijk(f); print(len([p for p in r[0] if p not in f.pak]), "of", len(r[0]))
P
) (want 0 of about 60)"
echo "web engine 4.1: PDF reader $(ldd /usr/bin/atril | grep -c webkit), on the disk $(ls /usr/lib/*/libwebkit2gtk-4.1.so.0 2>/dev/null | wc -l) (want 0 and 0); thumbnails $(dpkg-query -W -f '${Version}' tumbler)"
echo "programs window: $(ls /usr/local/bin/anodizedos-programmas /usr/local/sbin/anodizedos-pakket 2>&1 | wc -l) of 2 files, polkit $(pkaction --action-id org.anodizedos.pakket 2>&1 | tail -1), helper refuses plank: $(sudo /usr/local/sbin/anodizedos-pakket weg plank | tail -1); GTK 4 theme packed: $(ls /usr/share/themes/*/gtk-4.0/gtk.gresource 2>/dev/null | wc -l) (want 0)"
echo "diversions: $(dpkg-divert --list | grep -c "\.debian") files safe from updates, os-release $(dpkg-divert --list /usr/lib/os-release | grep -c .) (want 1)"
echo "music: $(dpkg-query -W -f '${Package} ${Version}' gapless 2>&1) (want anodizedos), $(gsettings get com.github.neithern.g4music rotate-cover) turning cover (want false); games in the path of shortcuts: $(XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user show-environment | grep -c "^PATH.*/usr/games")"
sudo journalctl -b -u anodizedos-voorladen --no-pager -o cat | tail -3; sudo journalctl -b -p err --no-pager -o cat | sort | uniq -c | sort -rn | head -8 | cut -c1-150
V
timeout 25 tests/vssh 'DISPLAY=:0 python3 -' < tests/focus.py   # new windows must get the focus
