# doomproef.sh [BASE DISK, default doel31]: does our Doom 3 program take the game over from a disc made for the Mac alone? In the emulator, disc in from the start (spelschijf.sh), opened as the desktop does it.
cd ~/Work/poweros; V=~/Work/poweros-v32; N=pwr-doom; export VU=$(cut -d: -f1 tests/testaccount) VM=$N; W=$(cut -d: -f2- tests/testaccount); r() { printf '%s\n' "$W" | timeout 60 tests/vssh "sudo -S -p '' $1"; }
podman run --rm -v $PWD:/work localhost/poweros-build qemu-img create -q -f qcow2 -b /work/tests/run/${1:-doel31}.qcow2 -F qcow2 /work/tests/run/laag-$N.qcow2
podman run -d --rm --name $N -e MON=mon-$N -e QMP=qmp-$N -e RES=1280x800 -v $PWD:/work localhost/poweros-build bash /work/tests/vm.sh -drive file=/work/tests/run/laag-$N.qcow2,format=qcow2,if=ide,index=0 -drive id=cd,if=ide,index=2,media=cdrom,format=raw,file=/work/tests/run/dvd/doom.iso -boot c >/dev/null
for i in $(seq 90); do timeout 6 tests/vssh 'systemctl is-active lightdm >/dev/null' 2>/dev/null && break; sleep 3; done
for i in $(seq 6); do sleep 15; bash tests/typ.sh $N password ret; for j in $(seq 8); do timeout 6 tests/vssh 'pgrep -x plank >/dev/null' 2>/dev/null && break 2; sleep 3; done; done; sleep 12   # the login screen may not be there yet
if ! tests/vssh 'test -e /etc/udev/rules.d/61-anodizedos-macschijf.rules'; then echo "older than 1.1.32: rule put in by hand"; tests/vssh 'cat > /tmp/r' < $V/overlay/etc/udev/rules.d/61-anodizedos-macschijf.rules; tests/vssh 'cat > /tmp/m' < $V/overlay/usr/share/anodizedos/macschijf.py
r 'sh -c "install -m755 /tmp/m /usr/share/anodizedos/macschijf.py; install -m644 /tmp/r /etc/udev/rules.d/61-anodizedos-macschijf.rules; udevadm control --reload; udevadm trigger --action=change /dev/sr0; udevadm settle"'; sleep 4; fi
tests/vssh 'cat > /tmp/doom3' < $V/src/doom3/doom3; tests/vssh 'cat > /tmp/doom.sum' < tests/run/dvd/doom.sum
tests/vssh 'export LC_ALL=C.UTF-8 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000; gio mount -l | grep "Volume("; gio mount -d /dev/sr0'
timeout 90 tests/vssh 'export LC_ALL=C.UTF-8; findmnt -no TARGET,FSTYPE,OPTIONS /dev/sr0; T=$(findmnt -no TARGET /dev/sr0); find "$T" -maxdepth 3 | head
sed "/^if not spel() or/,\$d" /tmp/doom3 > /tmp/deel.py; echo "neem(\"$T\", lambda *a: None, lambda: False); print(\"missing afterwards:\", spel())" >> /tmp/deel.py; python3 -I /tmp/deel.py; cd ~/Games/Doom\ 3/base && sha256sum -c /tmp/doom.sum | grep -c OK'
podman exec $N bash /work/tests/shot.sh $N; podman stop -t 1 $N >/dev/null; echo "DOOM DONE $(date +%T)"
