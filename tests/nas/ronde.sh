#!/bin/bash
# ronde.sh FROM TO: update the installed version FROM (run/basis/doelFROM.qcow2) to TO (run/bron/bronTO), restart, look whether all is well. Works on a throwaway layer: the disk of FROM is never written.
# ronde.sh start N: only start the disk of version N (a throwaway layer again) and judge that start.
# ronde.sh los N: lay the files of run/los (a tree from / on) over version N and keep that as run/basis/doelNlos.qcow2, switched off, for "start Nlos": a repair can be tried before there is an image with it.
# BEWAAR=1: keep the updated disk, switched off and not started yet, as run/basis/doelFROMnaarTO.qcow2, to look at its first start again and again (start FROMnaarTO).
# Report in run/verslag/DATE-FROM-TO: uitslag.txt (first line GOOD or FAULT), log.txt, na.txt, pictures, logs of the judged start (journal.txt, xorg.txt, lightdm.txt). Exit code 0 = good.
F=${1:?from} N=${2:?to}; cd /work; case $F in start|los) A=$N; N=${N##*naar}; N=${N%los};; *) A=$F;; esac; R=tests/run; B=$R/basis/doel$A.qcow2 S=$R/bron/bron$N; V=$R/verslag/$(date +%Y%m%d-%H%M%S)-$F-$A-$N-${HOSTNAME:0:4}
export VU=$(cut -d: -f1 tests/testaccount) RES=1280x800; W=$(cut -d: -f2- tests/testaccount)
for f in $B $(case $F in start) ;; los) echo $R/los/.;; *) echo $S/Packages;; esac); do [ -s $f ] || { echo "not here: $f"; exit 2; }; done
mkdir -p $V; exec > >(tee $V/log.txt) 2>&1; X=$R/werk-$HOSTNAME.qcow2; Q=; export MON=mon-$HOSTNAME
trap 'kill $Q 2>/dev/null; rm -f $X $R/$MON $R/serial-$MON.log' EXIT; trap 'exit 3' TERM INT
fouten=(); fout() { fouten+=("$1"); echo "FAULT $1"; }
klaar() { { [ ${#fouten[@]} = 0 ] && echo "GOOD $F -> $N in $((SECONDS/60)) min${hulp:+ (screen chosen again in the emulator:$hulp)}" || { echo "FAULT $F -> $N in $((SECONDS/60)) min"; printf ' - %s\n' "${fouten[@]}"; }; } | tee $V/uitslag.txt; sleep 1; exit $(( ${#fouten[@]} > 0 )); }
r() { printf '%s\n' "$W" | timeout ${T:-60} tests/vssh "sudo -S -p '' $1"; }
# Known, and only in the emulator (found 2026-12-28): anodizedos-gpu waits 20 s for the driver of a card that is no ATI or NVIDIA and then ties X to the firmware's screen. On a slow machine
# bochs-drm comes after that and takes the screen away: "no screens found": lightdm gives up after five tries, or goes on for ever when the tries are too slow for the limit of five in ten seconds. A G5 never goes that way. Only when the journal shows exactly this order
# the choice is made again, once, and the verdict says so; every other login screen that does not come is a fault.
wedloop() { r "journalctl -b --no-pager -o short-monotonic" | awk '/Finished anodizedos-gpu.service/{g=1} /Initialized bochs-drm/{if(g)b=1} END{exit !b}' && r "grep -q 'no screens found' /var/log/Xorg.0.log"; }
hulp=
aan() { local s=$SECONDS; rm -f $R/$MON; bash tests/vm.sh -drive file=/work/$X,format=qcow2,if=ide,index=0 -boot c & Q=$!
  until timeout 20 tests/vssh 's=$(systemctl is-active lightdm); [ "$s" = active ] || [ "$s" = failed ]' 2>/dev/null; do kill -0 $Q 2>/dev/null || { fout "$1: the emulator stopped"; return 1; }; [ $((SECONDS-s)) -gt 1200 ] && { bash tests/shot.sh vast-$MON; mv $R/vast-$MON.png $V/; fout "$1: no login screen after 20 minutes"; return 1; }; sleep 4; done
  echo "$1: login service after $((SECONDS-s)) s ($(date +%T))"
  # an active service is not yet a login screen: wait for the greeter and for a picture that is not empty (the login screen has about 10,000 colours, a black one 1)
  local k=0 t=$SECONDS geholpen=; while :; do bash tests/shot.sh beeld-$MON; k=$(identify -format %k $R/beeld-$MON.png); mv $R/beeld-$MON.png $V/$1.png
    [ "$k" -gt 3000 ] && timeout 20 tests/vssh 'pgrep -f lightdm-gtk-greeter >/dev/null' && break
    if [ -z "$geholpen" ] && [ "$(timeout 20 tests/vssh 'systemctl show -P NRestarts lightdm')" -ge 3 ] 2>/dev/null && wedloop; then geholpen=1; hulp="$hulp $1"; t=$SECONDS; echo "$1: bochs-drm came after the choice of the screen (emulator only): choice made again"
      T=120 r "sh -c 'systemctl stop lightdm; systemctl reset-failed; systemctl restart anodizedos-gpu; systemctl start lightdm'"; fi
    [ $((SECONDS-t)) -gt 300 ] && { fout "$1: no login screen in the picture 5 minutes after the service started ($k colours)"; return 0; }; sleep 5; done
  echo "$1: login screen in the picture after $((SECONDS-s)) s ($k colours)"; }
qemu-img create -q -f qcow2 -b /work/$B -F qcow2 $X || { fout "no work disk"; klaar; }
echo "round $F -> $N, $(date '+%F %T'), $(qemu-system-ppc64 --version | head -1)"
if [ $F = los ]; then
  aan voor || klaar; tar c -C $R/los . | timeout 120 tests/vssh 'cat > /tmp/los.tar'; T=300 r "sh -c 'tar x -C / --no-same-owner --no-overwrite-dir -f /tmp/los.tar && rm /tmp/los.tar && sync'" || fout "the files did not go over it"
  (cd $R/los; find . -type f -exec sha256sum {} +) | sed 's#  \./#  /#' | timeout 60 tests/vssh 'sha256sum -c --quiet' || fout "the files are not there as they should be"
  r "systemctl poweroff" >/dev/null 2>&1; for i in $(seq 150); do kill -0 $Q 2>/dev/null || break; sleep 2; done; kill -0 $Q 2>/dev/null && { fout "it did not switch off"; klaar; }
  o=$R/basis/doel${A}los.qcow2; rm -f $o; qemu-img convert -O qcow2 $X $o && chmod 444 $o || fout "the disk was not kept"; klaar
fi
if [ $F != start ]; then
aan voor || klaar
NIET=start T=5400 bash tests/bijwerkproef.sh werk $S > $V/bij.txt 2>&1; c=$?; cat $V/bij.txt; echo "update over $(date +%T), code $c"
[ $c = 124 ] && fout "the update was not ready after 90 minutes"
grep -q "^before:.*anodizedos-system 1\.[0-9]*\.$F " $V/bij.txt || fout "the disk did not hold version $F"
grep -q "^after:.*anodizedos-system 1\.[0-9]*\.$N " $V/bij.txt || fout "version $N is not installed after the update"
grep -q "^/etc/mpv/mpv.conf: OK" $V/bij.txt || fout "a setting of the user was changed"
grep -qE "^(FAILED|FAIL |E:)" $V/bij.txt && fout "the update reports: $(grep -m1 -E '^(FAILED|FAIL |E:)' $V/bij.txt)"
fi
if [ $F != start ]; then
r "systemctl poweroff" >/dev/null 2>&1; for i in $(seq 90); do kill -0 $Q 2>/dev/null || break; sleep 2; done
kill -0 $Q 2>/dev/null && { fout "switching off took longer than 3 minutes"; kill $Q; }; wait $Q 2>/dev/null
[ -z "$BEWAAR" ] || { qemu-img convert -O qcow2 $X $R/basis/doel${F}naar$N.qcow2 && chmod 444 $R/basis/doel${F}naar$N.qcow2 && echo "kept: doel${F}naar$N"; }
fi
aan na || klaar
timeout 60 tests/vssh 'cat > /tmp/na.sh' < tests/nas/na.sh; T=600 r "bash /tmp/na.sh" > $V/na.txt 2>&1; cat $V/na.txt
T=120 r "journalctl -b --no-pager -o short-monotonic" > $V/journal.txt; r "cat /var/log/Xorg.0.log" > $V/xorg.txt; r "sh -c 'tail -n 200 /var/log/lightdm/*.log'" > $V/lightdm.txt
f() { awk -v k="$1" '$1==k{print $2; exit}' $V/na.txt; }
[ -n "$(f kernel)" ] || fout "no answers after the restart"
[ "$(f kernel)" = "$(f newest)" ] || fout "running kernel $(f kernel), newest is $(f newest)"
[[ "$(f system)" = 1.*.$N ]] || fout "after the restart it is version $(f system)"
[ "$(f state)" = running ] || fout "system state after the restart: $(f state)"
[ "$(f login)" = active ] || fout "no login screen"
for k in failed audit waiting missing; do [ "$(f $k)" = 0 ] || fout "$k: $(f $k) (must be 0)"; done
[ $F = start ] || [ "$(f previous)" -ge 1 ] 2>/dev/null || fout "no previous kernel in the start menu"
klaar
