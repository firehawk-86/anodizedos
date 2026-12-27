#!/bin/bash
# insessie.sh CONTAINER 'command': run a command with the environment of the running desktop, as if started from the menu
cd "$(dirname "$0")/.."; export VM=$1; [ "$VM" = pwr-vm ] && export VU=${VU:-$(cut -d: -f1 tests/testaccount)}   # the installed test disk has an account of its own
echo "$2" | timeout ${T:-50} tests/vssh 'p=$(pgrep -u $(id -u) -x xfce4-panel | head -1); [ -n "$p" ] || { echo "no desktop yet"; exit 1; }; while IFS= read -r -d "" e; do export "$e"; done < /proc/$p/environ; cat > /tmp/insessie; . /tmp/insessie'
