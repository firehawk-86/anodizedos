#!/bin/bash
# g5-3dronde.sh dump|draw [ARGS]: copy the tools to the G5, arm "restart after a crash", then read the registers of the untouched card (dump) or draw one rectangle (draw; the stick is frozen meanwhile so a crash cannot damage it). Output also in g5info/3d/.
cd ~/Work/poweros; w=$1; shift; o=g5info/3d/$w-$(date +%H%M).txt
tar cf - -C tests g5regs.py dump3d.py -C ../build teken3d | tests/g5ssh 'tar xf - -C /tmp'
tests/g5ssh 'sudo sysctl -w kernel.panic=20 kernel.panic_on_oops=1 kernel.softlockup_panic=1 kernel.hardlockup_panic=1 2>&1 | tr "\n" " "; echo; sudo sync'
case $w in look) timeout 20 tests/g5ssh "sudo /tmp/teken3d look";; dump) timeout 50 tests/g5ssh 'uptime -p; sudo python3 /tmp/dump3d.py';; draw) timeout 50 tests/g5ssh "sync; sudo fsfreeze -f /run/live/medium && echo 'stick frozen'; sudo stdbuf -oL /tmp/teken3d ${*:-romzeroidle 4}; echo \"exit \$?\"; sudo fsfreeze -u /run/live/medium && echo 'stick released'; uptime";; esac 2>&1 | tee $o; echo "saved $o"
