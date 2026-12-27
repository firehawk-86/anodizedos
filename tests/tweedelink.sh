#!/bin/bash
# tweedelink.sh: (in a session of an emulator or the G5) Anode is open and another program asks for a page (a link in a mail, Help in the A menu): does it open? 30 to 90 s in the emulator.
# Until version 20 it did not: Anode swapped the numbers in the request when it sent them, but not when it read them.
# A small web server counts what is really asked for: titles come late in the slow emulator, and a title that was open already proves nothing.
p=$(pgrep -x xfce4-session | head -1); export $(tr "\0" "\n" < /proc/$p/environ | grep -E "^(DBUS_SESSION|GTK_|GDK_|GSK_|XDG_|MOZ_)"); export DISPLAY=:0; f=0; P=$((20000+RANDOM%9000))
W=$(mktemp -d); for i in 1 2 3; do echo "<title>LINK$i</title>$i" > $W/$i.html; done; python3 -u -m http.server $P --bind 127.0.0.1 --directory $W >/dev/null 2>$W/log & h=$!; trap 'kill $h; rm -rf $W' EXIT; sleep 2
komt() { local t=$SECONDS; for i in $(seq ${3:-90}); do grep -q "GET /$1.html" $W/log && { echo "ok   $2 ($((SECONDS-t)) s)"; return; }; sleep .5; done; echo "FAIL $2"; f=1; }
if pgrep -x firefox >/dev/null; then echo "Anode was open already"; else (setsid firefox http://127.0.0.1:$P/1.html >/dev/null 2>&1 &); komt 1 "first page" 160; fi
timeout 20 firefox http://127.0.0.1:$P/2.html; komt 2 "a second page in the browser that was open"
timeout 20 xdg-open http://127.0.0.1:$P/3.html 2>/dev/null; komt 3 "a link through the desktop"
exit $f
