#!/bin/bash
# vangnet.sh: does anodizedos-gpu fall back to safe graphics when it has to, and only then? Runs the script itself on the PC, with a G5 with an X1950 XT made of files. A few seconds, changes nothing outside a temporary folder.
cd "$(dirname "$0")/.."; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; goed=0; fout=0
D=$T/sys/bus/pci/devices/0; mkdir -p $D $T/{proc,dev,run/udev/data,var/log/lightdm,etc/X11/xorg.conf.d,bin,usr/lib,usr/share,lib/firmware/radeon} $T/sys/module/{radeon,firmware_class/parameters} $T/sys/bus/pci/drivers/radeon/0000:0a/drm/card0
echo 0x030000 > $D/class; echo 0x1002 > $D/vendor; echo 0x7244 > $D/device; echo root=x > $T/proc/cmdline; echo 226:0 > $T/sys/bus/pci/drivers/radeon/0000:0a/drm/card0/dev; : > $T/run/udev/data/c226:0
sed -E "s#(^|[ =\"'\`(\$<>;])/(sys|proc|dev|run|var|etc|usr|lib)/#\1$T/\2/#g; s#$T/dev/null#/dev/null#g" overlay/usr/local/sbin/anodizedos-gpu > $T/gpu
printf '#!/bin/sh\necho "$@" >> %s/modprobe\n' $T > $T/bin/modprobe; printf '#!/bin/sh\ncat %s/knop 2>/dev/null\n' $T > $T/bin/journalctl; printf '#!/bin/sh\n' > $T/bin/sync; chmod +x $T/bin/*; export PATH=$T/bin:$PATH
S=$T/var/lib/anodizedos; L=$T/var/log/lightdm/lightdm.log
start() { : > $T/modprobe; rm -f $T/knop; sh $T/gpu > $T/uit 2>&1; if [ -s $T/modprobe ]; then $(type -P grep) -q vram512=0 $T/modprobe && K=rom || K=vol; else K=veilig; fi; }
scherm() { sleep .02; echo "Greeter connected version=1" > $L; }
is() { [ "$2" = "$3" ] && goed=$((goed+1)) || { fout=$((fout+1)); echo "WRONG $1: $2 instead of $3"; tail -3 $S/gpu.log; }; }
start; is "first start" $K vol; scherm; sh $T/gpu stop; start; is "orderly restart, login screen was there" $K vol
start; is "power cut before the login screen" $K veilig; start; is "after one failure: everything again" $K vol; sh $T/gpu ok; is "good start: count is gone" "$(ls $S | $(type -P grep) -c x1950)" 0
start; start; is "power cut again, much later" $K veilig; start; is "still not the ROM" $K vol; start; is "two failures without a good one" $K veilig; start; is "now the ROM" $K rom; sh $T/gpu ok; start; is "and it stays the ROM" $K rom; sh $T/gpu ok
rm -f $S/x1950-uit; start; scherm; echo "Power key pressed short." > $T/knop; sh $T/gpu stop; start; is "power button with a black picture" $K veilig; start; sh $T/gpu ok
start; sh $T/gpu stop; start; is "orderly, but the login screen was never there (old log)" $K veilig; start; sh $T/gpu ok
start; sleep .02; echo "Launching X Server" > $L; sh $T/gpu stop; start; is "orderly, X without a login screen" $K veilig; start; sh $T/gpu ok
start; sleep .02; echo "Session pid=1: Running command /usr/sbin/lightdm-session startxfce4" > $L; sh $T/gpu stop; start; is "logs in by itself" $K vol
echo "good $goed wrong $fout"; [ $fout = 0 ]
