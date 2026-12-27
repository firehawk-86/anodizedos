#!/bin/bash
# vmdoe.sh NAME LIST [MAX SECONDS]: start a recording round in the emulator (runs on by itself; look with: VM=pwr-pgo-vm tests/vssh cat /tmp/pgo-w/NAME.log)
cd "$(dirname "$0")/../.."; export VM=${VM:-pwr-pgo-vm}; tar cf - -C tests/pgo ronde.py $2 | timeout 30 tests/vssh 'mkdir -p /tmp/pgo-w; tar xf - -C /tmp/pgo-w'
timeout 20 tests/vssh "cd /tmp/pgo-w; (setsid nohup env $ENVX python3 -u ronde.py $1 $2 $3 > $1.log 2>&1 < /dev/null &); sleep 1"
