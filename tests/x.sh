#!/bin/bash
# x.sh XDOTOOL-ARGS... : drive the desktop of the VM
exec ~/Work/poweros/tests/vssh "DISPLAY=:0 xdotool $*"
