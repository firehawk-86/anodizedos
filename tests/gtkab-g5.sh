#!/bin/bash
# gtkab-g5.sh DIR: (on the G5) the libgtk in DIR against the installed one: time to read the theme, and the style of 5286 made-up widgets must be the same, light or dark (MODE)
export DISPLAY=:0; N="env LD_LIBRARY_PATH=$1"; M=${MODE:-Light}; cd /tmp/kan; for i in 1 2; do echo "old: $(python3 themalaad.py 7 | tr '\n' ' ')"; echo "new: $($N python3 themalaad.py 7 | tr '\n' ' ')"; done
[ -s tg-oud-$M.txt ] || python3 themagelijk.py /usr/share/themes/WhiteSur-$M/gtk-3.0/gtk.css > tg-oud-$M.txt 2>/dev/null & $N python3 themagelijk.py /usr/share/themes/WhiteSur-$M/gtk-3.0/gtk.css > tg-nieuw-$M.txt 2>tg-nieuw.err; wait; tail -1 tg-nieuw-$M.txt; cmp tg-oud-$M.txt tg-nieuw-$M.txt && echo "$M: IDENTICAL" || echo "$M: DIFFERENT"; tail -2 tg-nieuw.err
