#!/bin/bash
# start.sh, in a container of its own: small test machine with the AnodizedOS kernel (/k), and the PC side in the same closed network. Results in /ts/uit/vm
set -e
python3 - <<'P'
import socket,struct,fcntl   # address 10.9.9.1 on lo:1, there is no ip command here
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); a=lambda x:struct.pack('16sH2s4s8s',b'lo:1',socket.AF_INET,b'\0\0',socket.inet_aton(x),b'\0'*8)
fcntl.ioctl(s,0x8916,a('10.9.9.1')); fcntl.ioctl(s,0x891c,a('255.255.255.255'))
P
 mkdir -p /i/bin /i/lib/modules /x; R=$(basename /k/lib/modules/*); M=/i/lib/modules/$R
dpkg-deb -x /work/build/aptcache/busybox_*ppc64.deb /x; cp $(find /x -name busybox -type f | head -1) /i/bin/busybox; L=/work/build/proefsysteem/r/usr/lib/powerpc64-linux-gnu; mkdir -p /i/lib64 /i/usr/lib/powerpc64-linux-gnu; cp -L $L/{libc.so.6,libm.so.6,libresolv.so.2} /i/usr/lib/powerpc64-linux-gnu/; cp -L $L/ld64.so.1 /i/lib64/ld64.so.1   # busybox of Debian is not static
cp /ts/uit/g5/tailscaled /i/bin/; ln -s tailscaled /i/bin/tailscale; cp /ts/vm/init /i/init; chmod +x /i/init
S=/k/lib/modules/$R; mkdir -p $M; cp $S/modules.{builtin,order,builtin.modinfo} $M/ 2>/dev/null || true
(cd $S && find kernel/net/netfilter kernel/net/ipv4 kernel/net/ipv6 kernel/lib kernel/crypto kernel/drivers/net/tun.ko* kernel/drivers/net/sungem_phy.ko* kernel/drivers/net/ethernet/sun kernel/drivers/net/wireguard -name '*.ko*' 2>/dev/null | cpio -pdm --quiet $M) || true
find $M -name '*.xz' -exec unxz {} +; depmod -b /i $R; (cd /i && find . | cpio -o -H newc --quiet | gzip -1) > /i.gz; ls -la /i.gz | awk '{print "initrd",$5}'
O=/ts/uit/vm; rm -f $O/ser $O/pc.log; cd /ts/uit/vm
W=/ts QEMU_CPU=970fx /ts/uit/vm/g5.test -test.v -test.run TestVM -test.timeout 140s > $O/pc.log 2>&1 & t=$!
sleep 1; timeout 140 qemu-system-ppc64 -L /work/tests/pc-bios -L /usr/share/qemu -M mac99,via=pmu -cpu 970fx -m 768 -kernel /k/boot/vmlinux-$R -initrd /i.gz -append "console=ttyPZ0 $EXTRA" -serial file:$O/ser -display none -nic user,model=sungem & q=$!
wait $t; echo "pc side: $?"; kill $q
