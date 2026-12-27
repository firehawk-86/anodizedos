#!/bin/bash
# lijsten-af.sh: start Firefox once with the start profile as it is now and wait until it has fetched and built its lists of dangerous sites and trackers (Google and Mozilla), then stop tidily -> /tmp/lwarm in the emulator, for lijsten-skel.sh.
# Needs a Firefox with src/patch_lijsten.py (before it, all lists from Google failed on big-endian). Runs by itself, 2 to 4 minutes; look with: tests/vssh cat /tmp/lwarm.log
cd ~/Work/poweros; export VM=${VM:-pwr-kaart}; timeout 15 tests/vssh 'pkill -9 -x firefox; sleep 1; rm -rf /tmp/lwarm /tmp/lh; mkdir -p /tmp/lh; : > /tmp/lwarm.log'
tar cf - -C overlay/etc/skel .mozilla | timeout 30 tests/vssh 'tar xf - -C /tmp/lh && ls -d /tmp/lh/.mozilla'
timeout 15 tests/vssh 'cat > /tmp/laf.sh; setsid nohup bash /tmp/laf.sh >> /tmp/lwarm.log 2>&1 < /dev/null & sleep 1' <<'V'
export HOME=/tmp/lh; P=.mozilla/firefox/poweros.default; C=/tmp/lh/.cache/mozilla/firefox/poweros.default; cd /tmp; s=$(date +%s); ok=0; sed -i '/browser.safebrowsing.provider/d' /tmp/lh/$P/prefs.js; firefox --headless about:blank > /tmp/lh.log 2>&1 &
for i in $(seq 60); do sleep 5; g=$(ls $C/safebrowsing/google4/*.metadata 2>/dev/null | wc -l); m=$(ls $C/safebrowsing/*.sbstore 2>/dev/null | wc -l); u=$(ls -d $C/safebrowsing-* 2>/dev/null | wc -l); t=$(grep -c 'provider\.\(google4\|mozilla\)\.lastupdatetime' /tmp/lh/$P/prefs.js); echo "$(($(date +%s)-s)) s: Google $g of 5 lists, Mozilla $m, busy $u, times saved $t"
 if [ $g -ge 5 ] && [ $m -ge 15 ] && [ $u = 0 ]; then ok=$((ok+1)); [ $ok -ge 4 ] && break; else ok=0; fi; done
f=$(pgrep -x firefox | head -1); kill $f; for i in $(seq 60); do kill -0 $f 2>/dev/null || break; sleep 1; done; mkdir /tmp/lwarm; mv $C/safebrowsing /tmp/lwarm/; mv /tmp/lh/$P/prefs.js /tmp/lwarm/; [ $ok -ge 4 ] && grep -q google4.lastupdatetime /tmp/lwarm/prefs.js && echo READY || echo "NOT COMPLETE"
V
