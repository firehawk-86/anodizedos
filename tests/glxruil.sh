#!/bin/bash
# glxruil.sh FILE: put this libglx.so in the running VM (VM=container), restart X, show visuals and renderer
cd ~/Work/poweros; tests/vssh 'sudo tee /usr/lib/xorg/modules/extensions/libglx.so >/dev/null; sudo systemctl restart lightdm; for i in $(seq 1 25); do DISPLAY=:0 timeout 5 xdpyinfo >/dev/null 2>&1 && break; sleep 1; done; export DISPLAY=:0; xdpyinfo | awk "/depth:/{d=\$2} /red, green, blue masks/{n[d\" \"\$5\" \"\$6\" \"\$7]++} END{for(k in n)print n[k],k}"; timeout 20 glxinfo -B 2>&1 | grep -E "renderer string|Accel|rror"' < $1
