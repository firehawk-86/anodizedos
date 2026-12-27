#!/bin/bash
# visuals.sh: visuals of the running X server; every one must have the channel order of the root window. VM=container
cd ~/Work/poweros; tests/vssh 'export DISPLAY=:0; xdpyinfo | awk "/red, green, blue masks/{n[\$5\" \"\$6\" \"\$7]++} END{for(k in n)print n[k],k}"; glxinfo -B 2>/dev/null | grep -E "renderer string|Accelerated"'
