#!/bin/bash
# klik.sh NAME WAIT XDOTOOL...: act in the VM, wait, take a picture
n=$1; w=$2; shift 2; cd ~/Work/poweros; tests/vssh "DISPLAY=:0 xdotool $*; sleep $w"; podman exec ${VM:-pwr-vm} bash -c "MON=${MON:-mon} bash /work/tests/shot.sh $n"
