#!/bin/bash
# vga.sh [KERNEL ARGS]: like kaart.sh, but with the plain emulated graphics card (3D in software), as container pwr-vga
# picture: tests/run/kaart.png, card messages: tests/run/vga.err, ssh on container pwr-vga port 2222
cd ~/Work/poweros; podman stop -t 1 pwr-vga >/dev/null 2>&1; rm -f tests/run/mon-vga; L=build/${LIVE:-live-prive}
podman run -d --rm --name pwr-vga -e X1900_TRACE=${TR:+/work/tests/run/$TR} -v $PWD:/work localhost/poweros-qemu bash -c "exec /work/build/qemu/out/qemu-system-ppc64 -L /work/tests/pc-bios -L /usr/share/qemu -M mac99,via=pmu,graphics=on -cpu 970fx -m 2048 -accel tcg,tb-size=1024 -vga std -display none -monitor unix:/work/tests/run/mon-vga,server,nowait -serial file:/work/tests/run/serial-vga.log -device usb-kbd -device usb-tablet -netdev user,id=n0,hostfwd=tcp::2222-:22 -device sungem,netdev=n0 -kernel /work/$L/vmlinux -initrd /work/$L/initrd.img -append 'boot=live noeject username=power $*' -drive file=/work/build/${ISO:-AnodizedOS-1.0-g5-prive.iso},media=cdrom,if=ide 2>/work/tests/run/vga.err" >/dev/null; s=$SECONDS
until timeout 8 podman exec pwr-vga true 2>/dev/null; do sleep 1; done; echo started
