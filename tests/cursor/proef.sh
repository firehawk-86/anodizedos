#!/bin/bash
# proef.sh voor|na: which loading cursor a click in the dock gives, in the emulator VM (default pwr-sl, QMP qmp-sl) with somebody logged in and the pointer over the empty desktop. xfwm4 starts again while neither X nor the settings know our cursor theme yet: what a login on a fast Mac can hit, xfwm4 then never looks again.
# "na" first makes our theme the fallback of X. X Y of a program in the dock that asks for a loading cursor: 623 760 (pictures).
cd "$(dirname "$0")/../.."; export VU=$(cut -d: -f1 tests/testaccount) VM=${VM:-pwr-sl}; W=$(cut -d: -f2- tests/testaccount); Q=${QMP:-qmp-sl}; D='export LC_ALL=C.UTF-8 DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus;'
timeout 10 tests/vssh 'cat > /tmp/welke.py' < tests/cursor/welke.py
[ "$1" != na ] || echo "$W" | timeout 20 tests/vssh "sudo -S -p '' sh -c 'printf \"[Icon Theme]\\nInherits=WhiteSur-cursors\\n\" > /usr/share/anodizedos/cursor.theme; update-alternatives --quiet --install /usr/share/icons/default/index.theme x-cursor-theme /usr/share/anodizedos/cursor.theme 200'"
timeout 10 tests/vssh 'tail -1 /usr/share/icons/default/index.theme; pkill -x ristretto; true'
cat > tests/run/cursor-in.sh <<'S'
xrdb -query > /tmp/xr; pkill -x xfsettingsd; sleep 1; grep -v "^Xcursor" /tmp/xr | xrdb -load; (setsid xfwm4 --replace >/dev/null 2>&1 &); sleep 14; xrdb -query | grep -c Xcursor
S
timeout 10 tests/vssh 'cat > /tmp/ci.sh' < tests/run/cursor-in.sh; timeout 28 tests/vssh "$D sh /tmp/ci.sh"
(timeout 16 tests/vssh "$D python3 /tmp/welke.py 9" > tests/run/cursor-uit.txt 2>&1 &); sleep 2; python3 tests/hand.py $Q 623,760 +1 >/dev/null; sleep 0.3; python3 tests/hand.py $Q 1200,300 >/dev/null; sleep 9; cat tests/run/cursor-uit.txt; timeout 10 tests/vssh "$D xrdb -load /tmp/xr; setsid xfsettingsd >/dev/null 2>&1 &"
