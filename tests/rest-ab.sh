#!/bin/bash
# rest-ab.sh: build the test stick image with the start improvements again
cd ~/Work/poweros; nice -n 12 podman run --rm --privileged --cpus 6 --name pwr-rest-beeld -v $PWD:/work localhost/poweros-build bash /work/tests/rest-beeld.sh > build/log-rest/beeld.log 2>&1 || { tail -5 build/log-rest/beeld.log; exit 1; }
cp --reflink=auto build/AnodizedOS-1.0-g5-usb-prive.img build/rest-beeld/b.img; nice podman run --rm -v $PWD:/work localhost/poweros-build bash -c 'cd /work/build/rest-beeld; debugfs -w -R "rm /live/filesystem.squashfs" "b.img?offset=34603008"; debugfs -w -R "write b.squashfs /live/filesystem.squashfs" "b.img?offset=34603008"' 2>&1 | grep -i error; echo klaar
