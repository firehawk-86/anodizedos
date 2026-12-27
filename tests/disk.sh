#!/bin/bash
# disk.sh [DISK]: start from the installed disk only (tests/run/DISK.qcow2, default doel); VM=NAME: another container than pwr-vm
cd ~/Work/poweros; export VU=$(cut -d: -f1 tests/testaccount); N=${VM:-pwr-vm}; M=mon; [ $N = pwr-vm ] || M=mon-$N; podman stop -t 3 $N >/dev/null 2>&1; rm -f tests/run/$M
podman run -d --rm --name $N -e MON=$M -e RES=${RES:-1920x1200} -e QMP=$QMP -v $PWD:/work localhost/poweros-build bash /work/tests/vm.sh -drive file=/work/tests/run/${1:-doel}.qcow2,format=qcow2,if=ide,index=0 -boot c >/dev/null; s=$SECONDS
until timeout 8 tests/vssh 'systemctl is-active lightdm >/dev/null' 2>/dev/null; do [ $((SECONDS-s)) -gt 420 ] && { echo "NOT started"; podman exec $N bash /work/tests/shot.sh disk$([ $N = pwr-vm ] || echo -$N); exit 1; }; sleep 4; done; sleep 15; podman exec $N bash /work/tests/shot.sh disk$([ $N = pwr-vm ] || echo -$N); echo "started after $((SECONDS-s)) s"
