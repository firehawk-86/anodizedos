#!/bin/bash
# vreemde.sh IMAGE: install a public image like somebody who has never seen it: only mouse and keyboard (tests/hand.py), nothing inside the system. Container pwr-c, disk tests/run/doel-pwr-c.qcow2, pictures tests/run/vr-*.png.
# STEP by step, because each step is short and the waiting is long:  start | kies | naam | wis | kijk   and after that tests/anna.sh for the start from the disk
cd ~/Work/poweros; H="python3 tests/hand.py qmp-c"
case $1 in
start) QMP=qmp-c MAX=${MAX:-150} exec bash tests/live.sh ${2:-AnodizedOS-1.0-g5-usb.img} pwr-c;;
kies) $H 770,679 +14 =vr-toets 906,650 +4 443,369 +3 906,650 +6 =vr-schijf;;       # Install, keyboard and time zone as they are, Light
naam) $H 640,338 +1 906,650 +3 ":Anna Example" !tab !tab password !tab password +1 =vr-naam 2:906,650 +1 =vr-wis;;   # a DOUBLE click on Next: the erase page must still be there
wis) $H 880,650 +6 460,470 =vr-werk;;
kijk) $H =vr-nu;;
esac
