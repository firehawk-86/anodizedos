#!/bin/bash
# pdf-g5.sh LABEL: (on the G5) ms from start to window and processor time of the PDF reader, empty and with a file of 40 pages
export DISPLAY=:0 LC_ALL=C.UTF-8; F=/tmp/kan/proef.pdf; [ -f $F ] || python3 - <<P
import cairo
s = cairo.PDFSurface("$F", 595, 842); c = cairo.Context(s)
for p in range(40):
    c.set_font_size(11)
    for i in range(60): c.move_to(50, 50 + i * 12.5); c.show_text(f"Page {p + 1}, line {i + 1}: the quick brown fox jumps over the lazy dog, again and again.")
    c.show_page()
s.finish()
P
t() { wmctrl -l | awk '{print $1}' | sort > /tmp/pa; local a=$(date +%s%N) w=; (setsid atril "$@" >/dev/null 2>/tmp/kan/pdf.log &); for i in $(seq 200); do w=$(wmctrl -lx | grep -i atril | awk '{print $1}' | sort | comm -13 /tmp/pa - | head -1); [ -n "$w" ] && break; sleep .02; done; T=$((($(date +%s%N)-a)/1000000)); sleep 1.5; P=$(pgrep -xo atril); C=$(awk '{print ($14+$15)*10}' /proc/$P/stat); M=$(awk '/^Pss:/{print int($2/1024)}' /proc/$P/smaps_rollup); [ -z "$SHOT" ] || import -window $w $SHOT; wmctrl -ic $w; sleep .6; pkill -x atril; }
for r in 1 2 3; do t; a="$T/$C"; t $F; echo "$1 empty $a ms/cpu   with a file $T/$C ms/cpu, $M MB"; done; grep -viE "dbus|^$" /tmp/kan/pdf.log | head -3
