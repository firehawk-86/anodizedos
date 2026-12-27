#!/bin/bash
# etcproef.sh: does an update treat the settings in /etc rightly? A made-up system, 1 s. Reason: version 18 took settings that were new since version 15 for removed ones, so First Steps and the daily look at updates were missing on the real G5.
cd "$(dirname "$0")/.."; R=$(mktemp -d); A=$R/usr/share/anodizedos; mkdir -p $A/etc $R/etc $R/var/lib/dpkg; f=0; h() { printf "%s" "$1" | sha256sum | cut -d' ' -f1; }
for n in gelijk anders weg nieuw; do printf "new $n" > $A/etc/$n; echo "etc/$n	$(h "old $n")	$(h "new $n")"; done > $A/etc-geschiedenis.tsv; printf "etc/gelijk\netc/anders\netc/weg\n" > $A/etc-15.list
printf "old gelijk" > $R/etc/gelijk; printf "my own" > $R/etc/anders   # "weg" was removed by the owner, "nieuw" did not exist in version 15
is() { w=$(cat $R/etc/$1 2>/dev/null || echo -); [ "$w" = "$2" ] && echo "ok   $3" || { echo "FAIL $3: '$w' instead of '$2'"; f=1; }; }
python3 -I uitgave/bijwerk-etc.py $R; is gelijk "new gelijk" "untouched setting brought up to date"; is anders "my own" "own change kept"; is weg - "removed setting stays away"; is nieuw "new nieuw" "setting that is new since version 15 arrives"
rm $R/etc/nieuw; printf "new later" > $A/etc/later; printf "newer gelijk" > $A/etc/gelijk; python3 -I uitgave/bijwerk-etc.py $R; is nieuw - "next update: removed setting stays away"; is later "new later" "next update: new setting arrives"; is gelijk "newer gelijk" "next update: brought up to date"
rm -rf $R; exit $f
