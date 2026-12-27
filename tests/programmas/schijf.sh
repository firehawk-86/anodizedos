#!/bin/bash
# schijf.sh CONTAINER "NAME [ALSO...]" ...: install programs of the list on an installed test disk (tests/disk.sh, somebody logged in), open each from its shortcut and take a picture (tests/run/schijf-NAME.png)
cd "$(dirname "$0")/../.."; export VM=$1 VU=$(cut -d: -f1 tests/testaccount); shift
for n; do a=${n%% *}
  r=$(cut -d: -f2 tests/testaccount | timeout 560 tests/vssh "sudo -S -p '' /usr/local/sbin/anodizedos-pakket zet $n" 2>&1 | tail -1); echo "$a: install $r"; [ "$r" = OK ] || continue
  d=$(timeout 20 tests/vssh "dpkg -L $n 2>/dev/null | grep '/applications/.*desktop\$' | head -1"); [ -n "$d" ] || { echo "$a: no shortcut"; continue; }
  T=20 tests/insessie.sh $VM "cd; wmctrl -l | sort > /tmp/voor; setsid python3 -W ignore -c 'import sys,time; from gi.repository import Gio; Gio.DesktopAppInfo.new_from_filename(sys.argv[1]).launch([],None); time.sleep(90)' $d >/tmp/start-$a.log 2>&1 </dev/null & sleep 1"
  sleep ${WACHT:-40}; podman exec $VM bash /work/tests/shot.sh schijf-$a
  T=20 tests/insessie.sh $VM "wmctrl -l | sort | comm -13 /tmp/voor - | cut -c1-120; grep -iE 'error|abort|fault|cannot' /tmp/start-$a.log | head -4 | cut -c1-160"
  timeout 10 tests/vssh "dmesg 2>/dev/null | grep -iE 'segfault|unhandled signal' | tail -3"; done
