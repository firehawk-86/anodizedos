#!/bin/bash
# live.sh IMAGE [NAME]: start the stick image through its own GRUB plus an empty 20 GB disk; report when the desktop answers. NAME = container (default pwr-vm)
cd ~/Work/poweros; N=${2:-pwr-vm}; [ $N = pwr-vm ] && M=mon Q=doel || M=mon-$N Q=doel-$N; export VM=$N; podman stop -t 1 $N >/dev/null 2>&1; rm -f tests/run/$M tests/run/$Q.qcow2; podman run --rm -v $PWD:/work localhost/poweros-build qemu-img create -q -f qcow2 /work/tests/run/$Q.qcow2 20G
podman run -d --rm --name $N -e RES=${RES:-1920x1200} -e MON=$M ${QMP:+-e QMP=$QMP} ${RTC:+-e RTC=$RTC} -v $PWD:/work localhost/poweros-build bash /work/tests/vm.sh -drive file=/work/build/$1,format=raw,if=ide,index=0,snapshot=on -drive file=/work/tests/run/$Q.qcow2,format=qcow2,if=ide,index=1 -boot c >/dev/null; s=$SECONDS
# a public image has no key, so ask the screen: the desktop bar at the top is light or dark, the boot screens are black or yellow
until timeout 8 tests/vssh 'pgrep -x plank >/dev/null' 2>/dev/null; do [ $((SECONDS-s)) -gt ${MAX:-420} ] && { echo "no answer over ssh after $((SECONDS-s)) s"; break; }; sleep 4; done; sleep 12; podman exec $N bash /work/tests/shot.sh live-$N; echo "$1: $((SECONDS-s)) s"
