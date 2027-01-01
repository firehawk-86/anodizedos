#!/bin/bash
# kaartkeus.sh: which driver, settings, 3D library and X configuration does anodizedos-gpu choose, on made-up Macs? The script itself runs on the PC with a /sys made of files; a stand-in for modprobe does what the kernel does. Changes nothing outside a temporary folder.
#   kaartkeus.sh                   the Macs with a Radeon HD: is every choice the one written at the top of anodizedos-gpu?
#   kaartkeus.sh vergelijk COMMIT  all Macs without one: does the program do exactly the same as that of COMMIT? Every start: driver and options, X settings, library, BIOS folder, mpv, notes, log
#   kaartkeus.sh toon              the same Macs, everything printed. SH=dash: another shell than sh (AnodizedOS has dash). ALLEEN="*7244*": only these cards
cd "$(dirname "$0")/.."; export T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p $T/bin; S=$T/var/lib/anodizedos; L=26.3.3-1.so
cat > $T/bin/modprobe <<'M'
#!/bin/bash
echo "modprobe $*" >> $T/gedaan; d=$1; case $d in radeon) v=0x1002;; nouveau) v=0x10de;; *) exit 0;; esac; [ -e $T/regel ] && exit 0; mkdir -p $T/sys/module/$d/parameters $T/sys/bus/pci/drivers/$d; for x in "${@:2}"; do echo "${x#*=}" > $T/sys/module/$d/parameters/${x%%=*}; done
for p in $T/sys/bus/pci/devices/*; do [[ $(< $p/class) = 0x03* && $(< $p/vendor) = $v ]] || continue; o=$(< $p/driver_override); [ -z "$o" ] || [ "$o" = $d ] || continue; k=$(< $p/soort); [[ $k = *weigert* ]] && continue
 for c in $T/sys/class/drm/card?; do [ -e $c ] && [ "$(readlink -f $c/device)" = "$(readlink -f $p)" ] && rm -r $c; done; [[ $k = *kapot* ]] && continue   # the firmware's screen is gone first
 n=0; while [ -e $T/sys/class/drm/card$n ]; do n=$((n+1)); done; mkdir -p $p/drm/card$n/card$n-DVI-I-1; echo 226:$n > $p/drm/card$n/dev; [[ $k = *leeg* ]] && echo disconnected > $p/drm/card$n/card$n-DVI-I-1/status || echo connected > $p/drm/card$n/card$n-DVI-I-1/status
 ln -s $p $T/sys/bus/pci/drivers/$d/${p##*/}; ln -sfn $T/sys/bus/pci/drivers/$d $p/driver; ln -s $p $p/drm/card$n/device; ln -s $p/drm/card$n $T/sys/class/drm/card$n; : > $T/run/udev/data/c226:$n; done
M
printf '#!/bin/sh\ncat $T/knop 2>/dev/null\n' > $T/bin/journalctl; printf '#!/bin/sh\n' > $T/bin/sync; printf '#!/bin/sh\ncat $T/kern 2>/dev/null\n' > $T/bin/dmesg; chmod +x $T/bin/*; export PATH=$T/bin:$PATH
prog() { sed -E "s#(^|[ =\"'\`(\$<>;])/(sys|proc|dev|run|var|etc|usr|lib)/#\1$T/\2/#g; s#$T/dev/null#/dev/null#g"; }
# mac CARD...: a new Mac, nothing remembered. CARD = vendor:device[,fw][,leeg][,weigert][,kapot]: fw = the firmware's screen is on it, leeg = no monitor, weigert = the driver refuses it, kapot = the driver fails after it took the screen
mac() { rm -rf $T/{sys,proc,dev,run,var,etc,usr,lib} $T/regel; KAARTEN="$*"; mkdir -p $T/{proc,dev/dri,var/log/lightdm,etc/X11/xorg.conf.d,etc/anodizedos,lib/firmware/radeon} $T/usr/{lib/powerpc64-linux-gnu,lib/anodizedos/gl/{r300,nv30,r600},share/anodizedos/videobios-vrij/radeon,lib/anodizedos/videobios-eigen/radeon}
 : > $T/usr/share/anodizedos/videobios-vrij/radeon/vbios-1002-7244.bin; : > $T/usr/lib/anodizedos/videobios-eigen/radeon/vbios-1002-7244.bin; for m in r300 nv30 r600; do : > $T/usr/lib/anodizedos/gl/$m/libgallium-$L; done; : > $T/usr/lib/powerpc64-linux-gnu/libgallium-$L; ln -s libgallium-$L $T/usr/lib/anodizedos/gl/r600/r600_drv_video.so; mkdir -p $T/proc/sys/kernel; echo 7.3.11-anodizedos8 > $T/proc/sys/kernel/osrelease
 printf '%s\n' 4150 4e48 4a48 5d52 7240 7244 7249 724b > $T/usr/lib/anodizedos/gl/r300/cards; cp src/mesa/r600/cards $T/usr/lib/anodizedos/gl/r600/cards; ln -s ../../powerpc64-linux-gnu/libgallium-$L $T/usr/lib/anodizedos/gl/libgallium-$L; }
# start [WORDS]: one start of the Mac with these words on the boot line; U = what came out
start() { rm -rf $T/sys $T/run; mkdir -p $T/run/udev/data $T/sys/{module/firmware_class/parameters,class/drm,bus/pci/{devices,drivers},bus/platform/drivers/of-display}; : > $T/sys/module/firmware_class/parameters/path; : > $T/gedaan; echo "root=x $*" > $T/proc/cmdline; i=0
 for k in $KAARTEN; do i=$((i+1)); p=$T/sys/bus/pci/devices/000$((i-1)):0a:00.0; mkdir -p $p; v=${k%%,*}; echo 0x${v%:*} > $p/vendor; echo 0x${v#*:} > $p/device; echo 0x030000 > $p/class; echo $k > $p/soort; : > $p/driver_override; : > $p/modalias
  [[ $k = *,fw* ]] && { n=$(ls $T/sys/class/drm | grep -c card); mkdir $T/sys/class/drm/card$n; mkdir -p $p/of; ln -s $p $T/sys/class/drm/card$n/device; ln -s $T/sys/bus/platform/drivers/of-display $p/driver; }; done
 p=$T/sys/bus/pci/devices/0009:00:01.0; mkdir -p $p; echo 0x106b > $p/vendor; echo 0x0050 > $p/device; echo 0x020000 > $p/class; rm -f $T/knop; ${SH:-sh} $T/gpu > $T/uit 2>&1; toestand; }
toestand() { U="$({ cat $T/gedaan; echo "gpu=$(cat $T/run/anodizedos-gpu)"; echo "library=$(readlink $T/usr/lib/anodizedos/gl/libgallium-$L)"; echo "firmware=$(cat $T/sys/module/firmware_class/parameters/path)"; echo "notes=[$(cd $S; ls | grep -v gpu.log | tr '\n' ' ')]"; echo "mpv=$(tr '\n' ' ' < $T/run/anodizedos-mpv.conf)"
 echo "log=$(sed -E 's/^\S+ \S+ //' $S/gpu.log 2>/dev/null | tail -3 | tr '\n' '|')"; echo "said=$(cat $T/uit)"; cat $T/etc/X11/xorg.conf.d/20-anodizedos-gpu.conf 2>/dev/null || echo "no X settings"; } 2>&1 | sed "s#$T##g")"; }
goed_() { ${SH:-sh} $T/gpu ok; }
# --- the Macs of before: every word of the boot line, and a row of good and failed starts
gewoon() { K=("1002:7244,fw" "1002:7249,fw" "1002:724b,fw" "1002:7240,fw" "1002:4150,fw" "1002:4e48,fw" "1002:4a48,fw" "1002:5d52,fw" "1002:5961,fw" "10de:0141,fw" "10de:0142,fw" "10de:0092,fw" "10de:009d,fw" "10de:0321,fw" "1234:1111,fw" "" "1002:7244" "10de:0141" "1002:7249,fw,weigert" "1002:7249,fw,kapot" "10de:0141,fw,weigert" "10de:0141,fw,kapot"
  "1002:7244,fw 10de:0141,fw" "10de:0141,fw 1002:7244,fw" "10de:0141,fw 10de:0092,fw" "10de:0141,fw 10de:0092" "10de:0141,fw 1002:7249,weigert" "1002:7244,fw 1002:7249")
 for k in "${K[@]}"; do [[ $k = ${ALLEEN:-*} ]] || continue; for w in "" anodizedos.gpu=safe anodizedos.gpu=force anodizedos.x=exa anodizedos.x=noaccel anodizedos.x=glamor anodizedos.bios=free anodizedos.bios=none anodizedos.bios=own anodizedos.mesa=debian "anodizedos.gpu=safe anodizedos.x=exa" radeon.dpm=1; do
  for f in - vbios.bin vbios-1002-7244.bin; do [ $f = - ] || case "$k $w" in *7244*bios*|"1002:7249,fw ") ;; *) continue;; esac; mac $k; [ $f = - ] || : > $T/lib/firmware/radeon/$f
   s=0; for na in ok niets niets ok niets ok stop niets niets niets ok; do s=$((s+1)); start $w; echo "=== [$k] [$w] file $f, start $s, then $na"; echo "$U"; case $na in ok) goed_;; stop) sleep .02; echo "Greeter connected version=1" > $T/var/log/lightdm/lightdm.log; ${SH:-sh} $T/gpu stop;; esac; done; done; done; done; }
if [ "$1" = vergelijk ]; then O=${2:-hd5770}; git show $O:overlay/usr/local/sbin/anodizedos-gpu | prog > $T/gpu; gewoon > $T.oud; prog < overlay/usr/local/sbin/anodizedos-gpu > $T/gpu; gewoon > $T.nieuw
 n=$(grep -c "^===" $T.oud); r=0; if cmp -s $T.oud $T.nieuw; then echo "ok   $n starts of Macs without a Radeon HD: the program of $O and the new one do the same, $(wc -l < $T.oud) lines, sha256 $(sha256sum < $T.oud | cut -c1-16) and $(sha256sum < $T.nieuw | cut -c1-16)"; else echo "FAIL differences:"; diff $T.oud $T.nieuw | head -40; r=1; fi
 rm -f $T.oud $T.nieuw; exit $r; fi
prog < overlay/usr/local/sbin/anodizedos-gpu > $T/gpu
if [ "$1" = toon ]; then gewoon; exit; fi
# --- Macs with a Radeon HD. is WHAT WANTED...: every WANTED (a line, or a part of one) must be in U; !WANTED must not
goed=0; fout=0; is() { local n=$1 w m=; shift; for w in "$@"; do if [ "${w:0:1}" = "!" ]; then grep -qF -- "${w:1}" <<< "$U" && m="$m, there is: ${w:1}"; else grep -qF -- "$w" <<< "$U" || m="$m, missing: $w"; fi; done; if [ -z "$m" ]; then goed=$((goed+1)); [ -z "$V" ] || echo "ok   $n"; else fout=$((fout+1)); echo "WRONG $n$m"; echo "$U" | sed 's/^/      /'; fi; }
O="modprobe radeon dpm=0 aspm=0 pcie_gen2=0 uvd=1 audio=0 runpm=0"; O0=${O/uvd=1/uvd=0}; FILM="mpv=hwdec=vaapi,vaapi-copy hwdec-codecs=h264 "; HD=1002:68b8; GF=10de:0142,fw
DRIED=(gpu=radeon 'AccelMethod" "glamor' 'DRI3" "on' 'TearFree" "on' 'Driver "radeon"' 'AutoAddGPU" "false' library=r600/ "notes=[3d-trying ]" "!nouveau" "$FILM")
KAAL=(gpu=safe "$O0" "!hwdec" 'Driver "modesetting"' 'kmsdev" "/dev/dri/card0"' 'SWcursor" "true' 'AccelMethod" "none' library=../../ "!glamor")
VEILIG=(gpu=safe "!hwdec" 'kmsdev" "/dev/dri/card0"' 'AnodizedOS safe' library=../../ "!modprobe" "!Radeon HD\"")
mac $GF $HD; start; is "GeForce and HD 5770" "$O" "${DRIED[@]}" 'BusID "PCI:10@1:0:0"' "mpv=" "!display-resample"; [ "$(grep -c modprobe <<< "$U")" = 1 ] || is "only one driver" x; goed_; start; is "again after a good start" "${DRIED[@]}"
start; is "GeForce and HD 5770, failed start: safe graphics on the GeForce" "${VEILIG[@]}" "notes=[radeon-hd-mis ]" ; start; is "and the next one tries again" "${DRIED[@]/notes=*/notes=[3d-trying radeon-hd-mis ]}"; goed_; start; is "a good one wipes that out" "${DRIED[@]}"; goed_
mac $GF $HD; start; start; start; start; is "two failed starts in a row: safe graphics" "${VEILIG[@]}" "notes=[radeon-hd-uit ]" "from now on without it"; start; is "and it stays that way" "${VEILIG[@]}" "notes=[radeon-hd-uit ]" "failed twice"
start anodizedos.gpu=force; is "force tries again" "${DRIED[@]}"; goed_; start; is "and then as always" "${DRIED[@]}"
mac 10de:0142 $HD; start; is "GeForce without a monitor, so without a firmware screen" "${DRIED[@]}"; start; is "failed start there: the driver without 3D on the HD 5770" gpu=safe "$O0" "!hwdec" 'Driver "modesetting"' 'SWcursor" "true' "notes=[3d-trying ]" "!radeon-hd-mis"
mac $GF $HD; start anodizedos.gpu=safe; is "GeForce and HD 5770, safe from the boot menu" "${VEILIG[@]}"
mac $HD $GF; start; is "the other way round in the slots" "${DRIED[@]}" 'BusID "PCI:10@0:0:0"'
mac $GF $HD,leeg; start; is "GeForce and HD 5770, no monitor on the HD 5770" gpu=safe 'kmsdev" "/dev/dri/card0"' "AnodizedOS safe" library=../../ "notes=[]" "no monitor"; start; is "again" gpu=safe "no monitor"
mac $GF $HD,weigert; start; is "GeForce and HD 5770, the kernel refuses the card" gpu=safe "AnodizedOS safe" "notes=[]" "did not take the card"
mac $GF $HD; : > $T/regel; start; is "with the rule of kaart-g5.sh (radeon never loads)" gpu=safe "AnodizedOS safe" "notes=[]" "did not take the card"
mac $HD; start; is "HD 5770 alone" "$O" "${DRIED[@]}" 'BusID "PCI:10@0:0:0"'; goed_; start; is "good start remembered" "${DRIED[@]}"
start; is "alone, one failed start: the driver without 3D" "${KAAL[@]}" "notes=[3d-trying ]"; goed_; grep -q "desktop reached without 3D" $S/gpu.log && goed=$((goed+1)) || { fout=$((fout+1)); echo "WRONG log after a start without 3D"; }
start; is "and everything again after a good one" "${DRIED[@]}"; start; is "failed again" "${KAAL[@]}"; start; is "failed without 3D too: no driver" gpu=safe "!modprobe" "no X settings" library=../../ "notes=[]" ssh; start; is "then everything again" "${DRIED[@]}"
mac $HD; start; start; sleep .02; echo "Greeter connected version=1" > $T/var/log/lightdm/lightdm.log; ${SH:-sh} $T/gpu stop; start; is "alone, without 3D and shut down in order" "${DRIED[@]}"
mac $HD; start anodizedos.gpu=safe; is "alone, safe from the boot menu" "${KAAL[@]}"; start anodizedos.gpu=safe; is "alone, safe failed" gpu=safe "!modprobe" "no X settings"; start anodizedos.gpu=safe; is "alone, safe tried again" "${KAAL[@]}"
mac $HD; start; start anodizedos.gpu=force; is "alone, force after a failed start" "${DRIED[@]}"; start anodizedos.gpu=force; start; is "force does not leave a wrong note behind" "${KAAL[@]}"
mac $HD,kapot; start; is "alone, the driver fails" gpu=safe "no X settings" "$O" "notes=[3d-trying ]"; start; is "alone, the driver fails again" gpu=safe "no X settings" "notes=[3d-trying ]"; start; is "third start without the driver" "!modprobe" "notes=[]"
mac $HD; start radeon.aspm=1 radeon.dpm=1; is "one option on trial" "$O aspm=1 dpm=1" "${DRIED[@]}"; start radeon.aspm=1; is "not in the start after a failure" "${KAAL[@]}" "!aspm=1"
mac $HD; start anodizedos.x=exa; is "EXA, with our library for programs" 'AccelMethod" "EXA"' library=r600/ BusID gpu=radeon; start anodizedos.gpu=force anodizedos.x=noaccel; is "NoAccel" 'NoAccel" "true"' BusID gpu=radeon
mac $HD; start anodizedos.mesa=debian; is "Debian's Mesa: EXA, not glamor" 'AccelMethod" "EXA"' library=../../ "!glamor"; mac $HD; rm $T/usr/lib/powerpc64-linux-gnu/*; : > $T/usr/lib/powerpc64-linux-gnu/libgallium-27.0.0-1.so; start; is "Debian has a newer Mesa: EXA" 'AccelMethod" "EXA"' "!glamor"
mac $HD; : > $T/lib/firmware/radeon/vbios.bin; start; is "a plain BIOS file in the folder: no folder set for this card" "${DRIED[@]}" "!videobios"
mac 1002:7244,fw $HD; start; is "X1950 XT and HD 5770: the X1950 as always" "modprobe radeon" "!dpm=0" library=r300/ MatchDriver "!BusID" "mpv=video-sync=display-resample"; [ "$(cat $T/sys/bus/pci/devices/0001:0a:00.0/driver_override)" = none ] && goed=$((goed+1)) || { fout=$((fout+1)); echo "WRONG: radeon takes the HD 5770 too"; }
mac $GF 1002:9588; start; is "GeForce and an HD 2600 XT (never tried): the GeForce as always" "modprobe nouveau" library=nv30/ 'MatchDriver "nouveau"' "!radeon "; mac 1002:9588; start; is "HD 2600 XT alone: as before" "modprobe radeon" MatchDriver "!dpm=0" library=../../
mac $HD; printf '# text\nmpv\n\n#gtk\nanode=1\n' > $T/etc/anodizedos/radeon-hd; start; is "things on trial" "$FILM" "include=/usr/share/anodizedos/mpv-radeon-hd.conf" "on trial: mpv anode=1"; [ "$(cat $T/run/anodizedos-radeon-hd)" = " mpv anode=1 " ] && goed=$((goed+1)) || { fout=$((fout+1)); echo "WRONG words: $(cat $T/run/anodizedos-radeon-hd)"; }
start; is "nothing on trial without 3D" "${KAAL[@]}" "mpv=" "!include="; [ -e $T/run/anodizedos-radeon-hd ] && { fout=$((fout+1)); echo "WRONG words without 3D"; } || goed=$((goed+1))
mac 1002:7244,fw; echo anode=1 > $T/etc/anodizedos/radeon-hd; start; [ -e $T/run/anodizedos-radeon-hd ] && { fout=$((fout+1)); echo "WRONG words for another card"; } || goed=$((goed+1))
# film decoding only with the kernel that has the repair, and with our library
for k in 7.3.11-anodizedos8 7.3.11-anodizedos9 7.4.2-anodizedos10 7.4.2-anodizedos12-proef; do mac $HD; echo $k > $T/proc/sys/kernel/osrelease; start; is "film decoding with kernel $k" "$O" "$FILM"; done
for k in 7.3.11-anodizedos7 7.3.11-anodizedos7-proef 7.3.10-poweros1 7.3.9+deb14-powerpc64 7.4.2; do mac $HD; echo $k > $T/proc/sys/kernel/osrelease; start; is "no film decoding with kernel $k" "$O0" "${DRIED[@]/mpv=*/!hwdec}"; done
mac $HD; rm $T/usr/lib/anodizedos/gl/r600/r600_drv_video.so; start; is "no film decoding without the driver for it" "$O0" "!hwdec"; mac $HD; start radeon.uvd=0; is "film decoding off on the boot line" "$O uvd=0" "${DRIED[@]/mpv=*/!hwdec}"
mac $HD; echo "radeon 0000:0a:00.0: disabling GPU acceleration" > $T/kern; start; is "the 3D part fails its test: without 3D at once" gpu=safe 'Driver "modesetting"' 'SWcursor" "true' library=../../ "!glamor" "!hwdec" "failed its test"; goed_; echo "radeon 0001:06:00.0: disabling GPU acceleration" > $T/kern; start; is "another card's message" "${DRIED[@]}"; rm $T/kern
mac 1002:7244,fw; start; is "X1950 XT: no film decoding" "!uvd" "!hwdec"; mac 10de:0141,fw; start; is "GeForce: no film decoding" "!uvd" "!hwdec"
echo "good $goed wrong $fout"; [ $fout = 0 ]
