#!/bin/bash
# klik-venster.sh DISK [ID ...]: tests/klik-venster.py on a throwaway layer over an installed disk (tests/run/DISK.qcow2). EXTRA=FOLDER: files that go over the system first (as root, owner root), VOOR='command' runs as admin before it. TAAL=nl_NL.UTF-8.
cd ~/Work/poweros; H=$(dirname "$(readlink -f "$0")"); D=${1:?disk}; shift; export VM=${VM:-pwr-klik} VU=$(cut -d: -f1 tests/testaccount); W=$(cut -d: -f2- tests/testaccount); X=doel-klik-$VM
adm() { printf '%s\n' "$W" | tests/vssh "sudo -S -p '' $*"; }
podman run --rm -v $PWD:/work localhost/poweros-build qemu-img create -q -f qcow2 -b /work/tests/run/$D.qcow2 -F qcow2 /work/tests/run/$X.qcow2
QMP=${QMP:-qmp-klik} RES=1280x800 bash tests/disk.sh $X | cut -c1-120
printf '%s ALL=(ALL) NOPASSWD: ALL\n' "$VU" | tests/vssh 'cat > /tmp/su'; adm "install -m 440 -o root -g root /tmp/su /etc/sudoers.d/proef"   # only on this throwaway layer
[ -z "$EXTRA" ] || tar c --owner=0 --group=0 -C "$EXTRA" . | tests/vssh 'sudo -n tar x -C / --no-same-permissions -p'
[ -z "$VOOR" ] || tests/vssh "$VOOR"
for i in $(seq 14); do bash tests/typ.sh $VM password ret >/dev/null 2>&1; sleep 12; tests/vssh 'pgrep -x plank >/dev/null' && break; done; tests/vssh 'pgrep -x plank >/dev/null' || { echo "FAIL: not logged in"; podman stop -t 3 $VM >/dev/null; exit 1; }
sleep 25; tests/vssh 'cat > /tmp/kv.py' < $H/klik-venster.py; [ -z "$KIJK" ] || tests/vssh "$KIJK"; tests/vssh "MAX=${MAX:-90} python3 -I /tmp/kv.py $*"; [ -z "$FOTO" ] || eval "$FOTO"
podman stop -t 3 $VM >/dev/null; rm -f tests/run/$X.qcow2; echo "KV-DONE $(date +%T)"
