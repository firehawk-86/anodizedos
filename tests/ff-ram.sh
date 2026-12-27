#!/bin/bash
# ff-ram.sh: install the newest Firefox package in the running live G5 (memory only, gone after a restart). Refuses while the owner's Firefox is open.
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
timeout 55 tests/g5ssh 'pgrep -x firefox >/dev/null && { echo "Firefox is open, not touched"; exit 1; }; cat > /tmp/kan/ff.deb && sudo dpkg -i /tmp/kan/ff.deb 2>&1 | tail -1; rm -f /tmp/kan/ff.deb; grep BuildID /usr/lib/firefox/application.ini; md5sum < /usr/lib/firefox/libxul.so' < build/debs/firefox153_poweros1_ppc64.deb 9>&-; echo "exit $?"; md5sum < build/ff153/obj/dist/firefox/libxul.so
