#!/bin/bash
# slotproef.sh SOCKET: the screensaver and the lock on an INSTALLED system in pwr-vm (start it with QMP=SOCKET). Pictures tests/run/slot-*.png. Uses the test account; never shows the password.
cd "$(dirname "$0")/.."; export VU=$(cut -d: -f1 tests/testaccount); H="python3 tests/hand.py $1"
v() { cat - <(:) | timeout 40 tests/vssh 'cat > /tmp/sp.sh; bash /tmp/sp.sh'; }
K='export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u); export DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus XAUTHORITY=$HOME/.Xauthority'
echo "$K; pgrep -ax xfce4-screensav || echo 'service not running'; xfconf-query -c xfce4-screensaver -p /lock/enabled; nohup anodizedos-slot >/dev/null 2>&1 & sleep 5; xfce4-screensaver-command --query" | v
$H =slot-1-beveiliging '!spc' +3 =slot-2-vraag :fout '!ret' +4 =slot-3-fout
echo "$K; echo after a wrong password:; xfce4-screensaver-command --query" | v
$H +5 '!spc' +2 password '!ret' +9 =slot-4-open
echo "$K; echo after the right password:; xfce4-screensaver-command --query; journalctl -b --no-pager -q 2>/dev/null | grep -i 'screensaver' | tail -5" | v
