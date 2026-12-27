# toets.sh IMAGE KEY...: start a stick image (see wissel.sh) up to the menu, then one picture after every key, in /tmp/toets-N$i.png. In a poweros-build container.
# Arrow keys do not reach OpenBIOS here: ctrl-n is down, ctrl-p up, ret chooses. RES=1920x1200x8 is what the G5's firmware gives; S = seconds until the menu stands there.
I=$1; shift; n=${N:-t}; m() { echo "$1" | socat -t1 - unix-connect:/tmp/m-$n >/dev/null; }; rm -f /tmp/m-$n
(qemu-system-ppc64 -L /work/tests/pc-bios -L /usr/share/qemu -M mac99,via=pmu -cpu 970fx -m 1024 -accel tcg,tb-size=256 -vga std -g ${RES:-1920x1200x8} -display none -monitor unix:/tmp/m-$n,server,nowait -serial file:/tmp/ser-$n -drive file=$I,format=raw,if=ide,index=0,snapshot=on -boot c >/tmp/q-$n.log 2>&1 &)
sleep ${S:-7}; i=0; for k in "$@"; do i=$((i+1)); m "sendkey $k"; sleep ${P:-2}; m "screendump /tmp/$n.ppm"; sleep .4; convert /tmp/$n.ppm /tmp/toets-$n$i.png; done; m quit; tail -c 200 /tmp/ser-$n | tr -d '\033'
