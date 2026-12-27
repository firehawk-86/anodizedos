#!/bin/bash
# build QEMU with the fake X1900; source: build/qemu/get.sh
cd ~/Work/poweros; exec podman run --rm -v $PWD:/work localhost/poweros-qemu bash /work/tests/qbuild-in.sh
