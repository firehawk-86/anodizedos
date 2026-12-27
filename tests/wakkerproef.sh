#!/bin/bash
# wakkerproef.sh NAME: (on the PC, live private image running in emulator NAME) does the installer's own function wakker() keep the screensaver away, and does it come back afterwards? Waiting time 1 minute, about 3 minutes in all.
cd "$(dirname "$0")/.."; VM=$1 timeout 230 tests/vssh 'cat > /tmp/wp.sh; bash /tmp/wp.sh' <<'Z'
p=$(pgrep -x xfce4-session | head -1); export $(tr "\0" "\n" < /proc/$p/environ | grep -E "^(DBUS_SESSION|XDG_)"); export DISPLAY=:0
q() { gdbus call --session --dest org.xfce.ScreenSaver --object-path /org/xfce/ScreenSaver --method org.xfce.ScreenSaver.$1; }
xfconf-query -c xfce4-screensaver -p /saver/idle-activation/delay -n -t int -s 1; xfconf-query -c xfce4-screensaver -p /saver/idle-activation/delay
cat > /tmp/wp.py <<'P'
# the real function, taken out of the installer window as it is in the image
import ast, os, subprocess, sys, time
src = open("/usr/local/sbin/anodizedos-install-venster").read(); f = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "wakker"); d = {"os": os, "subprocess": subprocess}; exec(compile(ast.Module([f], []), "wakker", "exec"), d)
class S: pass
s = S(); d["wakker"](s); time.sleep(int(sys.argv[1])); s.wek.stdin.close(); print("helper ended with", s.wek.wait(20))
P
sudo env PKEXEC_UID=$(id -u) python3 /tmp/wp.py 105 & sleep 12; xdotool mousemove 500 500; echo "asked by: $(q GetInhibitors)"
sleep 88; echo "after 88 s without a touch, helper on:  active $(q GetActive)   (want false)"; wait; sleep 75; echo "75 s after the helper left: active $(q GetActive)   (want true)"
Z
