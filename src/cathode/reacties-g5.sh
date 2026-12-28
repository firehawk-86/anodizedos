#!/bin/bash
# reacties-g5.sh [ID]: (on the G5) the comments of one real film, behind the locked screen: no pointer, the buttons are pressed through the accessibility service. No sound, own folders, so the owner's lists stay as they are.
P=$(pgrep -u $UID -x xfce4-session | head -1); [ -n "$P" ] || { echo "nobody is logged in on the screen"; exit 1; }
while IFS= read -r -d '' v; do case $v in DISPLAY=*|XAUTHORITY=*|DBUS_SESSION_BUS_ADDRESS=*|XDG_RUNTIME_DIR=*|LANG=*|XDG_DATA_DIRS=*) export "$v" ;; esac; done < /proc/$P/environ
xfce4-screensaver-command --query | grep -q "is active" || { echo "the screen is in use: not now"; exit 2; }; pgrep -x cathode >/dev/null && { echo "Cathode is open"; exit 2; }
H=$(mktemp -d); mkdir -p $H/{c,d,k}; printf '[Cathode]\nvolume=0\n' > $H/c/cathode.ini; ln -s ~/.config/gtk-3.0 $H/c/ 2>/dev/null
XDG_CONFIG_HOME=$H/c XDG_DATA_HOME=$H/d XDG_CACHE_HOME=$H/k CATHODE_PRAAT=1 cathode "https://youtu.be/${1:-WhWc3b3KhnY}" > $H/uit.txt 2>&1 & C=$!
cat > $H/knop.py <<'Y'
import time
from gi.repository import Gio, GLib
A = "org.a11y.atspi."; NUL = "/org/a11y/atspi/null"
adres = Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.a11y.Bus", "/org/a11y/bus", "org.a11y.Bus", "GetAddress", None, None, 0, 5000).unpack()[0]
F = Gio.DBusConnectionFlags; bus = Gio.DBusConnection.new_for_address_sync(adres, F.AUTHENTICATION_CLIENT | F.MESSAGE_BUS_CONNECTION, None, None)
def vraag(n, i, m, a=None): return bus.call_sync(n[0], n[1], i, m, a, None, 0, 8000).unpack()
def eigen(n, i, e): return vraag(n, "org.freedesktop.DBus.Properties", "Get", GLib.Variant("(ss)", (A + i, e)))[0]
def alle(n, d=0):
    if n[1] == NUL or d > 40: return
    yield n
    for k in vraag(n, A + "Accessible", "GetChildren")[0]: yield from alle(k, d + 1)
def app(): return next(k for k in vraag(("org.a11y.atspi.Registry", "/org/a11y/atspi/accessible/root"), A + "Accessible", "GetChildren")[0] if eigen(k, "Accessible", "Name").lower() == "cathode")
def zicht(n): return vraag(n, A + "Accessible", "GetState")[0][0] >> 25 & 1   # 25: showing
def druk(goed):
    for n in alle(app()):
        t = eigen(n, "Accessible", "Name")
        if goed(t) and A + "Action" in vraag(n, A + "Accessible", "GetInterfaces")[0] and zicht(n): print("press:", t, int(time.time() * 1000), flush=True); vraag(n, A + "Action", "DoAction", GLib.Variant("(i)", (0,))); return
    print("not found", flush=True)
druk(lambda t: t in ("Reacties", "Comments")); time.sleep(4)
druk(lambda t: t.split(" ")[-1] in ("antwoorden", "replies")); time.sleep(3)
print("labels:", sum(1 for n in alle(app()) if vraag(n, A + "Accessible", "GetRoleName")[0] == "label"))
Y
sleep 12; cpu() { awk '{ print $14 + $15 }' /proc/$C/stat; }; a=$(cpu); python3 $H/knop.py; b=$(cpu); echo "processor of Cathode itself meanwhile: $(((b-a)*10)) ms"
grep -E "stap 3|comments:|WARNING|CRITICAL|fout" $H/uit.txt | grep -v '"fout": *null' | cut -c1-160; grep VmRSS /proc/$C/status; import -window "$(xdotool search --onlyvisible --pid $C 2>/dev/null | tail -1)" $H/beeld.png 2>/dev/null; cp $H/beeld.png ~/proef/cathode/r5/ 2>/dev/null
kill $C; sleep 1.5; pgrep -x "cathode|mpv" || echo closed; case $H in /tmp/tmp.*) rm -r "$H" ;; esac
