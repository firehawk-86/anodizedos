#!/bin/bash
# runs inside localhost/poweros-qemu: QEMU for ppc64 with the fake X1900 (tests/x1900.c)
cd /work/build/qemu/src && cp /work/tests/rest-x1900.c hw/display/x1900.c
grep -q x1900.c hw/display/meson.build || sed -i "63a system_ss.add(when: 'CONFIG_ATI_VGA', if_true: files('x1900.c'))" hw/display/meson.build
# Debian removes firmware blobs from the source; empty files are enough to configure
for b in $(sed -n '/^blobs = \[/,/^\]/p' pc-bios/meson.build | grep -oE "'[^']+'" | tr -d "'"); do [ -e pc-bios/$b ] || touch "pc-bios/$b"; done
for b in $(grep -oE "'[a-z0-9_-]+\.dtb'|'[a-z0-9_-]+'" pc-bios/dtb/meson.build 2>/dev/null | tr -d "'"); do [ -e pc-bios/dtb/$b.dts ] || :; done
mkdir -p ../out && cd ../out; rm -f fail
[ -f build.ninja ] || ../src/configure --target-list=ppc64-softmmu --disable-docs --disable-werror --enable-slirp --disable-tools --disable-guest-agent --disable-gtk --disable-sdl --disable-vnc --disable-xen --disable-kvm --disable-install-blobs > conf.log 2>&1 || { tail -15 conf.log; exit 1; }
nice ninja -j4 qemu-system-ppc64 > ninja.log 2>&1; grep -E 'error|FAILED' ninja.log | head -30; ls -la qemu-system-ppc64
