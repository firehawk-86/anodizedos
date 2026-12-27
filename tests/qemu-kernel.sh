#!/bin/bash
# boot the kernel alone with a tiny init; screenshot after N seconds
cd /tmp && mkdir -p i/{bin,proc,sys,dev} x && B=$(ls /work/build/aptcache/busybox*.deb 2>/dev/null | head -1)
[ -n "$B" ] || { F=$(awk -v RS= '/^Package: busybox-static\n/' /work/build/Packages-sid | sed -n 's/^Filename: //p'); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o b.deb; B=b.deb; }
dpkg-deb -x $B x; cp $(find x -name busybox -type f | head -1) i/bin/busybox
cat > i/init <<'I'
#!/bin/busybox sh
/bin/busybox mount -t proc p /proc; /bin/busybox mount -t sysfs s /sys; /bin/busybox mount -t devtmpfs d /dev
exec >/dev/console 2>&1
/bin/busybox grep -m3 -E 'cpu|machine|platform' /proc/cpuinfo; /bin/busybox cat /proc/fb; /bin/busybox ls /dev/dri
/bin/busybox dmesg | /bin/busybox grep -iE 'ofdrm|fb0|drm|windfarm|dcbz|pmac' 
echo "ANODIZEDOS-INIT-OK"; /bin/busybox sleep 1000
I
chmod +x i/init; (cd i && find . | cpio -o -H newc --quiet | gzip) > i.gz
timeout 50 qemu-system-ppc64 -L /work/tests/pc-bios -L /usr/share/qemu -M mac99,via=pmu -cpu 970fx -m 1024 -kernel /work/build/kdeb/boot/vmlinux-* -initrd i.gz -append "console=tty0 console=ttyPZ0" -serial file:/tmp/ser -display none -monitor unix:/tmp/mon,server,nowait -g 1024x768x32 &
for i in $(seq 1 40); do sleep 1; grep -q 'ANODIZEDOS-INIT-OK\|Kernel panic' /tmp/ser 2>/dev/null && break; done; sleep 2; echo "after $i s"
echo 'screendump /tmp/s.ppm' | socat - unix-connect:/tmp/mon >/dev/null; sleep 1; convert /tmp/s.ppm /work/tests/kernel.png; echo quit | socat - unix-connect:/tmp/mon >/dev/null; tail -25 /tmp/ser | cut -c1-150
