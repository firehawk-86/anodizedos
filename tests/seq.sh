#!/bin/bash
# seq.sh NAME WAIT CMD... : run fullscreen program in the VM, print the 4 bar colours, close it
cd ~/Work/poweros; n=$1; w=$2; shift 2
timeout 15 tests/vssh "export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; (setsid $* >/tmp/$n.log 2>&1 & echo \$! >/tmp/$n.pid); sleep .5"
for i in $(seq 1 $((w/3))); do sleep 3; podman exec pwr-vm bash /work/tests/shot.sh s-$n; c=$(magick tests/run/s-$n.png -format '%[hex:u.p{200,600}] %[hex:u.p{480,600}] %[hex:u.p{800,600}] %[hex:u.p{1120,600}]' info:); [ "$(echo $c | tr ' ' '\n' | sort -u | wc -l)" = 4 ] && echo $c | grep -qE '^(F|0[0-9A-F]F)' && break; done; echo "$n na $((i*3)) s: $c"
