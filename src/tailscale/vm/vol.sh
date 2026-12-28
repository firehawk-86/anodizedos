#!/bin/bash
# vol.sh: the whole AnodizedOS (a copy of a test disk) in an emulated G5, with the private network of invented computers. Container ats-gui, no internet. Results in uit/vol
cd "$(dirname "$0")/.."
if [ ! -d /ts ]; then podman rm -f -t 1 ats-gui >/dev/null 2>&1; rm -rf uit/vol/{net,mon,qmp,ser}; mkdir -p uit/vol/net
 exec podman run -d --rm --name ats-gui --network none --cap-add NET_ADMIN -e NAMEN="telefoon nas macbook imac" -v ~/Work/poweros:/work:ro -v $PWD:/ts localhost/poweros-build bash /ts/vm/vol.sh; fi
python3 - <<'P'
import socket,struct,fcntl   # 10.9.9.1 on lo:1, there is no ip command here; the guest reaches it through the network of qemu
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); a=lambda x:struct.pack('16sH2s4s8s',b'lo:1',socket.AF_INET,b'\0\0',socket.inet_aton(x),b'\0'*8)
fcntl.ioctl(s,0x8916,a('10.9.9.1')); fcntl.ioctl(s,0x891c,a('255.255.255.255'))
P
D=/ts/uit/vol/net NET_IP=10.9.9.1 W=/ts /ts/uit/pc/net.test -test.run TestNet -test.v -test.timeout 5h > /ts/uit/vol/net.log 2>&1 &
[ -e /ts/uit/vol/laag.qcow2 ] && [ -z "$NIEUW" ] || qemu-img create -q -f qcow2 -b schijf.qcow2 -F qcow2 /ts/uit/vol/laag.qcow2
exec qemu-system-ppc64 -L /work/tests/pc-bios -L /usr/share/qemu -M mac99,via=pmu -cpu 970fx -m 2048 -accel tcg,tb-size=1024 -g 1280x800x32 -display none -monitor unix:/ts/uit/vol/mon,server,nowait -qmp unix:/ts/uit/vol/qmp,server,nowait -serial file:/ts/uit/vol/ser -device usb-kbd -device usb-tablet -netdev user,id=n0,hostfwd=tcp::2222-:22 -device sungem,netdev=n0 -drive file=/ts/uit/vol/laag.qcow2,format=qcow2,if=ide,index=0 -boot c
