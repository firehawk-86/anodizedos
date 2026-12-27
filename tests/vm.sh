#!/bin/bash
# vm.sh: emulated Power Mac (970fx). Extra qemu arguments may follow. QMP=NAME: a socket for tests/hand.py (mouse and keyboard from outside).
exec qemu-system-ppc64 -L /work/tests/pc-bios -L /usr/share/qemu -M mac99,via=pmu -cpu 970fx -m 2048 -accel tcg,tb-size=1024 -g ${RES:-1280x800}x32 -display none -monitor unix:/work/tests/run/${MON:-mon},server,nowait ${QMP:+-qmp unix:/work/tests/run/$QMP,server,nowait} -serial file:/work/tests/run/serial-${MON:-mon}.log -device usb-kbd -device usb-tablet -netdev user,id=n0,hostfwd=tcp::2222-:22 -device sungem,netdev=n0 "$@"
