#!/bin/bash
# udevwacht.sh oud|nieuw: does the start wait for a USB device that does not answer? (the Apple Cinema display on the real G5). Every USB device in the start file gets a rule that reads from a pipe which stays silent for 35 s: the worker itself hangs, as it does on the display.
# Needs tests/run/doel-udev-$1.qcow2, a copy of an installed system. "nieuw" puts our own hook of today on it first.
cd ~/Work/poweros; export VU=$(cut -d: -f1 tests/testaccount) VM=pwr-u-$1; W=$(cut -d: -f2 tests/testaccount); v() { timeout ${T:-60} tests/vssh "$@"; }
QMP=qmp-u-$1 RES=1280x800 bash tests/disk.sh doel-udev-$1 >/dev/null || { echo "$1: does not start"; exit 1; }
[ $1 = oud ] || v 'cat > /tmp/hook' < overlay/etc/initramfs-tools/hooks/zz-anodizedos-klein
T=200 v "cat > /tmp/p.sh; echo '$W' | sudo -S -p '' bash /tmp/p.sh" <<'P'
set -e; export PATH=/usr/sbin:/usr/bin:/sbin:/bin; systemd-analyze | head -1
if [ -e /tmp/hook ]; then install -m755 /tmp/hook /etc/initramfs-tools/hooks/zz-anodizedos-klein; fi
cat > /etc/initramfs-tools/hooks/zzz-proef <<'H'
#!/bin/sh
[ "$1" = prereqs ] && exit 0
echo 'SUBSYSTEM=="usb", ENV{DEVTYPE}=="usb_device", IMPORT{file}="/run/pijp"' > "$DESTDIR/usr/lib/udev/rules.d/01-proef.rules"
printf '%s\n' 'mkfifo /run/pijp; (sleep 35; mv /run/pijp /run/pijp2; echo A=b > /run/pijp2) & ' 'udevadm trigger --action=add --subsystem-match=usb' 'sleep 0.3' > "$DESTDIR/proef-usb"; sed -i '1i . /proef-usb' "$DESTDIR/schijf-eerst"
H
chmod +x /etc/initramfs-tools/hooks/zzz-proef; update-initramfs -u 2>&1 | grep -v "^update-initramfs: Gen" || true; sync; (sleep 1; systemctl poweroff) >/dev/null 2>&1 &
P
for i in $(seq 30); do podman container exists $VM || break; sleep 2; done; QMP=qmp-u-$1 RES=1280x800 bash tests/disk.sh doel-udev-$1 >/dev/null || { echo "$1: does not start with a USB device that hangs"; exit 1; }
echo "== $1: with a USB device that does not answer"; T=150 v "cat > /tmp/r.sh; echo '$W' | sudo -S -p '' bash /tmp/r.sh" <<'P'
export PATH=/usr/sbin:/usr/bin:/sbin:/bin; echo "the system itself began after $(($(systemctl show -P UserspaceTimestampMonotonic)/1000)) ms"
dmesg | grep -E "Run /init|EXT4-fs .*mounted" | cut -c1-70 | head -2; for i in $(seq 25); do z=$(systemctl is-system-running); [ $z = starting ] || break; sleep 3; done; echo "state: $z"; systemctl --failed --no-legend
echo "USB: $(lsusb | wc -l), input: $(ls /dev/input | wc -l), disks by id: $(ls /dev/disk/by-uuid | wc -l), known to udev: $(ls /run/udev/data | wc -l), udevd: $(systemctl show -P MainPID systemd-udevd) should be the only one of $(pgrep -x systemd-udevd | paste -sd" ")"; timeout 20 udevadm settle && echo "nothing left waiting"
P
podman stop -t 3 $VM >/dev/null 2>&1
