#!/bin/bash
# startblok.sh: anodizedos-startblok against made-up Macs and real HFS images, in the build container (hfsutils). Good and failed ways; nothing of this computer is touched.
H=$(cd "$(dirname "$0")/.." && pwd); [ -n "$BINNEN" ] || exec podman run --rm --tmpfs /vol:size=1m -e BINNEN=1 -v "$H":/w:ro localhost/poweros-build bash /w/tests/startblok.sh
T=$(mktemp -d); export HOME=$T AO_PCI=$T/pci AO_RUN=$T AO_VAR=$T AO_DEEL=$T/deel.img AO_CARDS=/w/src/mesa/r600/cards AO_OPSTART=$T/opstart; P=/w/overlay/usr/local/sbin/anodizedos-startblok; S=/w/overlay/usr/share/anodizedos/boot; C=:System:Library:CoreServices; g=0 f=0
is() { if [ "$2" = "$3" ]; then g=$((g+1)); else f=$((f+1)); echo "WRONG $1: wanted [$2], got [$3]"; fi; }
mac() { AO_MODEL=$1; export AO_MODEL; shift; rm -rf $AO_PCI; n=0; for k in "$@"; do d=$AO_PCI/000$n:0a:00.0; n=$((n+1)); mkdir -p $d; echo 0x${k%:*} > $d/vendor; echo 0x${k#*:} > $d/device; echo 0x030000 > $d/class; done; rm -f $T/anodizedos-startblok; }
img() { rm -f $AO_DEEL; truncate -s 4M $AO_DEEL; hformat -l AnodizedOS $AO_DEEL > /dev/null; hmount $AO_DEEL > /dev/null; hmkdir :System; hmkdir :System:Library; hmkdir $C; [ "$1" = leeg ] || hcopy -r $1 $C:BootX; humount; }
LC_ALL=C sed "/^<BOOT-SCRIPT>\$/r $S/zonder-scherm.txt" $S/BootX > $T/met; is "the block fits in the start file" 1 $([ $(grep -ac null-console $T/met) -gt 0 ] && echo 1)
op() { printf '#!/bin/bash\n%s\n' "$1" > $AO_OPSTART; chmod 755 $AO_OPSTART; }
goed="[ \"\$1\" = again ] || exit 9; export HOME=$T; hformat -l AnodizedOS $AO_DEEL >/dev/null; hmount $AO_DEEL >/dev/null; hmkdir :System; hmkdir :System:Library; hmkdir $C; hcopy -r $T/met $C:BootX; humount"
k() { sh $P kijk; echo $?; }; m() { sh $P meld; cat $T/anodizedos-startblok 2>/dev/null || echo none; }
HD=1002:68b8 GF=10de:0141
img $S/BootX; mac PowerMac11,2 $HD $GF; is "old start file" 1 "$(k)"; is "told" mist "$(m)"; mac PowerMac11,2 $GF $HD; is "other order" mist "$(m)"
mac PowerMac11,2 $GF; is "no PC card" 0 "$(k)"; is "not told" none "$(m)"; mac PowerMac7,2 $HD; is "older G5" none "$(m)"; mac PowerMac11,2 1002:9999; is "unknown card" none "$(m)"
mac PowerMac11,2 $HD $GF; img $T/met; is "new start file" goed "$(m)"; img leeg; is "no start file on it" 2 "$(k)"; is "then nothing told" none "$(m)"; : > $AO_DEEL; is "no file system" 2 "$(k)"
img $S/BootX; op "$goed"; is "prepare" ready "$(sh $P zet 2>&1)"; is "after it" goed "$(m)"; is "copy gone" none "$(ls $T/start-voor.img 2>/dev/null || echo none)"; is "twice" "already there" "$(sh $P zet 2>&1)"
for w in "exit 1:refused" "hformat -l AnodizedOS $AO_DEEL >/dev/null; exit 1:half way" "$(echo "$goed" | sed "s#$T/met#$S/BootX#"):written without the block"; do img $S/BootX; a=$(sha256sum < $AO_DEEL); op "${w%:*}"; sh $P zet > /dev/null 2>$T/fout; is "${w##*:}, exit" 4 $?; is "${w##*:}, old one back" "$a" "$(sha256sum < $AO_DEEL)"; is "${w##*:}, still missing" mist "$(m)"; done
{ img $S/BootX; a=$(sha256sum < $AO_DEEL); AO_VAR=/vol sh $P zet > /dev/null 2>&1; is "disk full, exit" 3 $?; is "disk full, untouched" "$a" "$(sha256sum < $AO_DEEL)"; }
mac PowerMac11,2 $GF; sh $P zet > /dev/null 2>&1; is "nothing to prepare" 2 $?
echo "good $g wrong $f"; [ $f = 0 ]
