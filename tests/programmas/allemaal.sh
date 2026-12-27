#!/bin/bash
# allemaal.sh: (in the emulator) install every recommended program, open it, see if it lives, remove it. Result /tmp/allemaal.tsv; /tmp/foto-NAME tells the PC to take a picture
set -a; . /etc/environment.d/60-anodizedos.conf; set +a; export XDG_CURRENT_DESKTOP=XFCE XDG_SESSION_TYPE=x11 DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 LANG=nl_NL.UTF-8; P=/usr/local/sbin/anodizedos-pakket; : > /tmp/allemaal.tsv
wmctrl -l | cut -d' ' -f1 | sort > /tmp/voor
for n in ${*:-$(grep -v "^#" /usr/share/anodizedos/programmas.tsv | cut -f2 | cut -d" " -f1)}; do s=$SECONDS; had=$(dpkg-query -W -f '${db:Status-Abbrev}' $n 2>/dev/null | grep -c ^.i)
 r=$(sudo $P zet $n $(grep -v "^#" /usr/share/anodizedos/programmas.tsv | cut -f2 | grep "^$n " | cut -d" " -f2-) | tail -1); t=$((SECONDS-s)); mb=$(df -m --output=used / | tail -1)
 if [ "$r" != OK ]; then printf '%s\tNOT INSTALLED\t%s\n' $n "$r" >> /tmp/allemaal.tsv; continue; fi
 d=$(dpkg -L $n $(apt-cache depends --installed $n 2>/dev/null | awk '/Depends:/{print $2}' | grep "^$n\|^${n%-*}") 2>/dev/null | grep -E "/usr/(share|local/share)/applications/.*\.desktop$" | sort -u | while read f; do grep -q "^NoDisplay=true" $f || echo $f; done | head -1)
 if [ -z "$d" ]; then printf '%s\tNO SHORTCUT\t%ss\n' $n $t >> /tmp/allemaal.tsv; else
 J=$(date +%s); (setsid python3 -W ignore -c "import sys,time; from gi.repository import Gio; Gio.DesktopAppInfo.new_from_filename(sys.argv[1]).launch([],None); time.sleep(60)" $d > /tmp/start-$n.log 2>&1 &); w=; for i in $(seq 40); do sleep 2; w=$(wmctrl -l | cut -d' ' -f1 | sort | comm -13 /tmp/voor - | head -1); [ -n "$w" ] && break; done; o=$((i*2)); sleep ${WACHT:-22}; w=$(wmctrl -l | sort | cut -c1-90 | grep -vFf /tmp/voor | head -2 | cut -d' ' -f5- | tr '\n' '|')
 touch /tmp/foto-$n; for i in $(seq 10); do [ -e /tmp/foto-$n ] || break; sleep 1; done
 c=$(sudo journalctl --since @$J --no-pager 2>/dev/null | grep -ciE "segfault|dumped core|illegal instruction|bus error"); c2=$(dmesg 2>/dev/null | grep -c "$(basename "$(grep -m1 ^Exec= $d | cut -d= -f2 | cut -d' ' -f1)" | cut -c1-15)\[.*\(segfault\|unhandled\)")
 printf '%s\t%s\tinstall %ss\twindow after %ss: %s\tcrash %s %s\tused %s MB\t%s\n' $n "$([ -n "$w" ] && echo OPEN || echo "NO WINDOW")" $t $o "$w" $c $c2 $mb "$(grep -iE "error|abort|fault|cannot" /tmp/start-$n.log | head -1 | cut -c1-120)" >> /tmp/allemaal.tsv
 wmctrl -l | cut -d' ' -f1 | sort | comm -13 /tmp/voor - | xargs -rn1 wmctrl -ic; sleep 4; wmctrl -l | cut -d' ' -f1 | sort | comm -13 /tmp/voor - | while read x; do kill $(xprop -id $x _NET_WM_PID | grep -oE "[0-9]+$"); done 2>/dev/null; sleep 1; fi
 [ $had = 0 ] && { sudo $P weg $n | tail -1 | grep -qv OK && echo "$n: remove failed" >> /tmp/allemaal.tsv; sudo apt-get -y autoremove >/dev/null 2>&1 & }; wait
done; echo KLAAR >> /tmp/allemaal.tsv
