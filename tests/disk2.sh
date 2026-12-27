#!/bin/bash
# disk.sh: start from the installed disk only
cd ~/Work/poweros; podman stop -t 3 pwr-vm >/dev/null 2>&1; rm -f tests/run/mon
podman run -d --rm --name pwr-vm -e RES=${RES:-1920x1200} -v $PWD:/work localhost/poweros-build bash /work/tests/vm.sh -drive file=/work/tests/run/doel2.qcow2,format=qcow2,if=ide,index=0 -boot c >/dev/null; s=$SECONDS
until timeout 8 tests/vssh 'systemctl is-active lightdm >/dev/null' 2>/dev/null; do [ $((SECONDS-s)) -gt 420 ] && { echo "NOT started"; podman exec pwr-vm bash /work/tests/shot.sh disk; exit 1; }; sleep 4; done; sleep 15; podman exec pwr-vm bash /work/tests/shot.sh disk; echo "started after $((SECONDS-s)) s"
