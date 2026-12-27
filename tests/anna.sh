#!/bin/bash
# anna.sh [DISK]: start the disk that a stranger's installation made (tests/run/DISK.qcow2, default doel-pwr-c) in container pwr-d, for tests/hand.py (socket qmp-d)
cd ~/Work/poweros; podman stop -t 2 pwr-d >/dev/null 2>&1; rm -f tests/run/{mon-pwr-d,qmp-d}
exec podman run -d --rm --name pwr-d -e RES=1920x1200 -e MON=mon-pwr-d -e QMP=qmp-d -v $PWD:/work localhost/poweros-build bash /work/tests/vm.sh -drive file=/work/tests/run/${1:-doel-pwr-c}.qcow2,format=qcow2,if=ide,index=0 -boot c
