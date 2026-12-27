#!/bin/bash
# gui.sh NAME SECONDS CMD : run a program in the VM, picture, close it
n=$1; t=$2; shift 2; ~/Work/poweros/tests/vssh "export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000 LANG=nl_NL.UTF-8; setsid sh -c '$*' >/tmp/gui.log 2>&1 & sleep $t; cat /tmp/gui.log | grep -iE 'error|trace' | head -5"; podman exec pwr-vm bash /work/tests/shot.sh $n
