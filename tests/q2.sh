cd /tmp; V=$(ls /work/build/kdeb/boot/vmlinux-*); D="-L /work/tests/pc-bios -L /usr/share/qemu"
t() { n=$1; s=$2; shift 2; timeout $s qemu-system-ppc64 $D "$@" -nographic -monitor none -serial file:/tmp/$n.ser </dev/null >/tmp/$n.out 2>&1; echo "=== $n"; grep -v terminating /tmp/$n.out | tail -3 | cut -c1-160; tr -d '\r' < /tmp/$n.ser | tail -${L:-6} | cut -c1-160; }
t fw970 12 -M mac99,via=pmu -cpu 970fx -m 1024 > r1 & t fw970std 12 -M mac99 -cpu 970fx -m 1024 > r2 & L=30 t kern 40 -M mac99,via=pmu -cpu 970fx -m 1024 -kernel $V -append "console=ttyPZ0" > r3 & wait; cat r1 r2 r3
