#!/bin/bash
# ffvoorkeur-g5.sh: (on the G5) the new Firefox in /tmp/kan/ffn with (oud) and without (kaal) the loose settings of Debian's version 146: opening time in turns, then memory
cd /tmp/kan; pgrep -x firefox >/dev/null && { echo "Firefox is open: not now"; exit; }; S=/usr/share/firefox/browser/defaults
for v in oud kaal; do [ -d ff-$v ] && continue; cp -al ffn/firefox ff-$v; mkdir -p ff-$v/browser/defaults/preferences; ln -s /etc/firefox ff-$v/browser/defaults/syspref; cp $S/preferences/vendor.js ff-$v/browser/defaults/preferences/; [ $v = oud ] && cp $S/preferences/{firefox,debugger}.js ff-$v/browser/defaults/preferences/; cp -a pf-vink pf-$v; NA=9 bash /tmp/spelers/ffvenster-g5.sh 1 pf-$v=/tmp/kan/ff-$v/firefox >/dev/null; done
bash /tmp/spelers/ffvenster-g5.sh ${1:-3} pf-oud=/tmp/kan/ff-oud/firefox pf-kaal=/tmp/kan/ff-kaal/firefox
