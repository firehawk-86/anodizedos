#!/bin/bash
while podman ps --format '{{.Names}}' | grep -q pwr-xserver; do sleep 2; done; ls ~/Work/poweros/build/debs/xserver-xorg-core_*.deb >/dev/null || { echo "xserver FAILED"; grep -nE ' error[: ]|Error [0-9]' ~/Work/poweros/build/xserver.log | head -5; tail -5 ~/Work/poweros/build/xserver.log | cut -c1-200; exit 1; }
exec ~/Work/poweros/build-all.sh
