export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 LANG=${1:-nl_NL.UTF-8}
wmctrl -c AnodizedOS; pkill -f bin/anodizedos-programma[s]; sleep 1; (setsid python3 /usr/local/bin/anodizedos-programmas > /tmp/venster.log 2>&1 &); sleep ${2:-20}; cat /tmp/venster.log; wmctrl -l | cut -c1-70 | tail -2
