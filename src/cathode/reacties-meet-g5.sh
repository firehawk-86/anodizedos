#!/bin/bash
# reacties-meet-g5.sh [ID] [HEIGHT]: (on the G5, on the owner's unlocked screen, only with their yes) what the comments cost while a film plays: load per program and lost pictures, step by step. About 50 s, no sound, own folders. PROG=other program to compare.
ID=${1:-WhWc3b3KhnY}; HG=${2:-1080}; P=$(pgrep -u $UID -x xfce4-session | head -1); [ -n "$P" ] || { echo "nobody is logged in on the screen"; exit 1; }
while IFS= read -r -d '' v; do case $v in DISPLAY=*|DBUS_SESSION*|XDG_*|GTK_*|GDK_*|LANG=*|LC_*|XAUTHORITY=*) export "$v" ;; esac; done < /proc/$P/environ; set -a; . /etc/environment.d/60-anodizedos.conf 2>/dev/null; set +a
xfce4-screensaver-command --query | grep -q "is active" && { echo "the screen is locked: not now"; exit 2; }; pgrep -x cathode >/dev/null && { echo "Cathode is open: not now"; exit 2; }
H=$(mktemp -d); mkdir -p $H/{c,d,k}; printf '[Cathode]\nvolume=0\nhoogte=%s\n' $HG > $H/c/cathode.ini; for f in gtk-3.0 mpv; do [ -e ~/.config/$f ] && ln -s ~/.config/$f $H/c/; done
XDG_CONFIG_HOME=$H/c XDG_DATA_HOME=$H/d XDG_CACHE_HOME=$H/k CATHODE_PRAAT=1 ${PROG:-cathode} "https://youtu.be/$ID" > $H/uit.txt 2>&1 & C=$!
for i in $(seq 200); do grep -q "stap 3" $H/uit.txt && break; sleep .1; done; grep -q "stap 3" $H/uit.txt || { echo "does not play: $(grep -o '"fout": "[a-z]*"' $H/uit.txt | tail -1)"; kill $C; exit 3; }
cat > $H/druk.py <<'Y'
# presses "Comments" through the accessibility service, so that the place of the window does not matter
from gi.repository import Gio, GLib
A = "org.a11y.atspi."; F = Gio.DBusConnectionFlags
adres = Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.a11y.Bus", "/org/a11y/bus", "org.a11y.Bus", "GetAddress", None, None, 0, 5000).unpack()[0]
bus = Gio.DBusConnection.new_for_address_sync(adres, F.AUTHENTICATION_CLIENT | F.MESSAGE_BUS_CONNECTION, None, None)
def vraag(n, i, m, a=None): return bus.call_sync(n[0], n[1], i, m, a, None, 0, 8000).unpack()
def naam(n): return vraag(n, "org.freedesktop.DBus.Properties", "Get", GLib.Variant("(ss)", (A + "Accessible", "Name")))[0]
def kind(n): return vraag(n, A + "Accessible", "GetChildren")[0]
def zoek(n, d=0):
    if n[1].endswith("/null") or d > 14: return None
    if naam(n) in ("Comments", "Reacties"): return n
    return next((r for r in (zoek(k, d + 1) for k in kind(n)) if r), None)
vraag(zoek(next(k for k in kind(("org.a11y.atspi.Registry", "/org/a11y/atspi/accessible/root")) if naam(k).lower() == "cathode")), A + "Action", "DoAction", GLib.Variant("(i)", (0,)))
Y
W=$(xdotool search --onlyvisible --class cathode | tail -1); xdotool windowactivate --sync $W; sleep 4; eval $(xdotool getwindowgeometry --shell $W); echo "window $WIDTH x $HEIGHT, asked for $HG lines, disturbed by: $(pgrep -x "unsquashfs|mksquashfs|apt|btop" -l | tr '\n' ' ')"
t() { local n=0 p d; for p in $(pgrep -x $1); do d=($(sed 's/.*) //' /proc/$p/stat 2>/dev/null)); n=$((n+${d[11]:-0}+${d[12]:-0})); done; echo $n; }
weg() { echo $(($(grep "request_id.:$1," $H/uit.txt | tail -1 | grep -oE '"data":[0-9]+' | tr -dc 0-9)+0)); }
D=(mpv cathode Xorg xfwm4)
m() { local a=() b=() i s=($(head -1 /proc/stat)) e o=0 n=0 v0=$(weg 5) l0=$(weg 6) t0=$(date +%s%N) r=""; for i in ${D[@]}; do a+=($(t $i)); done; eval "$2"; sleep .5; local d=$((($(date +%s%N)-t0)/1000000)); e=($(head -1 /proc/stat)); for i in 1 2 3 4 5 6 7 8; do o=$((o+s[i])); n=$((n+e[i])); done
    for i in 0 1 2 3; do r="$r ${D[i]} $((($(t ${D[i]})-a[i])*1000/d))%"; done; printf '%-22s both %3d%% |%s | lost pictures: %d late, %d not decoded, in %d ms\n' "$1" $((100-100*(e[4]-s[4])/(n-o))) "$r" $(($(weg 5)-v0)) $(($(weg 6)-l0)) $d; }
rol() { xdotool mousemove $((X+930)) $((Y+500)); for i in $(seq $2); do xdotool click $1; sleep .1; done; }
m "film, Up next" "sleep 7"; m "open the comments" "python3 $H/druk.py; sleep 2"; n=$(grep -c " comments:" $H/uit.txt); [ $n -gt 0 ] || { echo "the comments did not come: no measurement"; import -window root ~/reacties-meet.png; kill $C; exit 4; }; m "film, comments" "sleep 7"; m "scroll, loads more" "rol 5 45"; m "scroll back" "rol 4 45"; m "scroll the same part" "rol 5 30"; echo "drop counter read $(grep -c "request_id.:5," $H/uit.txt) times"; grep "comments:" $H/uit.txt | awk '{ print $2, $3 }' | tail -1
[ -z "$FOTO" ] || { import -window root ~/reacties-meet.png; xdotool getwindowgeometry $W getmouselocation; }; wmctrl -ic $W; sleep 2; pgrep -x "cathode|mpv" -l || echo closed; case $H in /tmp/tmp.*) rm -r "$H" ;; esac
