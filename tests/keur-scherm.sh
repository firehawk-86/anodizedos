#!/bin/bash
# keur-scherm.sh [VM]: the tests that need the desktop, with a time of their own: what does not answer is a failure and not a line that is missing (once lost behind the limit of keur.sh, 2026-12-28)
cd "$(dirname "$0")/.."; export VM=${1:-pwr-vm} VU=${2:-power}
timeout 75 tests/vssh 'DISPLAY=:0 python3 -' < tests/midden.py || echo "FAIL middle: no answer"   # the date stays in the middle of the bar
timeout 60 tests/vssh 'DISPLAY=:0 python3 -' < tests/focus.py || echo "FAIL focus: no answer in 60 s"   # new windows must get the focus
timeout 100 tests/vssh 'DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus python3 - 25 2>/dev/null' < tests/paginas.py | grep -E "^(FAIL|good)" || echo "FAIL pages: no answer in 100 s"   # every page of Settings opens
timeout 40 tests/vssh 'bash -s' < tests/portaal.sh | grep -E "^(FAIL|good)" || echo "FAIL portal: no answer in 40 s"
bash tests/belklik.sh | grep -E "^(FAIL|good)" || echo "FAIL bell: no answer"   # a click on a message opens its program
