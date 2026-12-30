export DISPLAY=:0; while IFS= read -r -d '' e; do case $e in DBUS*|XDG_RUNTIME*|XAUTH*|LANG=*) export "$e";; esac; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ
[ -z "$1" ] || export LANG=$1; ANODIZEDOS_PCI=/tmp/pci setsid nohup anodizedos-begin > /tmp/begin.log 2>&1 < /dev/null &
for i in $(seq 30); do sleep 1; wmctrl -lG | grep -iE "first steps|eerste stappen" && break; done; sleep 4; cat /tmp/begin.log
