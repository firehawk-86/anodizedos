#!/bin/bash
# kaart-film.sh [stand|speel|klein] (on the G5, as the user who is logged in, through ssh): does the Radeon HD decode films in the system as it is installed? CLIPS=folder with film-1080p.mp4, groot.mp4 (2560x1440), tien.mp4 (10 bits)
#   stand  the kernel, the driver, what anodizedos-gpu chose, the list of the driver. Shows nothing on the screen
#   speel  30 seconds of a 1080p film full screen with the settings of everybody, once by the card and once by the processor: pictures lost, processor time, warmth. Then the film that is too large and the one with 10 bits: has to go on by the processor
# Every line starts with ok or FAIL; the exit code is the number of FAILs
C=${CLIPS:-$HOME/proef/film/clips}; export DISPLAY=:0 XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}; f=0; G=/usr/lib/anodizedos/gl/r600; L=$(mktemp -d); trap 'rm -rf "$L"' EXIT
ok() { echo "ok   $*"; }; fout() { echo "FAIL $*"; f=$((f+1)); }; is() { local n=$1; shift; if "$@" >/dev/null 2>&1; then ok "$n"; else fout "$n"; fi; }
tijd() { awk '/^cpu /{print $2+$3+$4+$6+$7+$8, $5}' /proc/stat; }; warm() { local m=0 t; for t in /sys/bus/pci/drivers/radeon/0*/hwmon/hwmon*/temp1_input; do [ -r "$t" ] && m=$(($(<$t)/1000)); done; echo $m; }
stand() { ok "kernel $(uname -rv | cut -d' ' -f1,2)"; is "driver with film decoding" test "$(cat /sys/module/radeon/parameters/uvd)" = 1; head -2 /run/anodizedos-mpv.conf | tr '\n' ' ' > $L/c; is "mpv told to use the card: $(cat $L/c)" grep -q "^hwdec=vaapi,vaapi-copy hwdec-codecs=h264" $L/c
 sudo -n dmesg | grep -iE "uvd|ring 5|ring test|ib test|GPU lockup|GPU reset" > $L/d; sed 's/^/       /' $L/d | cut -c1-130; is "its processor started" grep -q "UVD initialized successfully" $L/d; if grep -qiE "lockup|reset|fail|error|not responding" $L/d; then fout "complaints of the kernel"; else ok "no complaints of the kernel"; fi
 glxinfo -B 2>/dev/null | grep -E "Device:|renderer string" | head -2 | sed 's/^ */       /'; readlink -f /usr/lib/anodizedos/gl/libgallium-*.so | grep -q /r600/ && ok "3D with our library" || fout "3D with another library"; }
# een NAME FILE SECONDS WANTED [options]: WANTED = vaapi, vaapi-copy or no
een() { local n=$1 b=$2 t=$3 w=$4 a z r h; shift 4; a=($(tijd)); timeout $((t+25)) /usr/local/bin/mpv --fullscreen --length=$t --log-file=$L/l --msg-level=all=v --term-status-msg='lost ${frame-drop-count} by the screen and ${decoder-frame-drop-count} by the decoder, way: ${hwdec-current}' "$@" "$b" < /dev/null 2>&1 | tr '\r' '\n' | grep -a "way:" | tail -1 > $L/r; z=($(tijd))
 r=$(sed 's/\x1b\[[0-9;]*[A-Za-z]//g' $L/r); h=${r##*way: }; h=${h%% *}; r="$n: $r, processors $(( 100*(z[0]-a[0])/((z[0]-a[0])+(z[1]-a[1])) ))%, card $(warm) degrees"; case "$h" in $w) ok "$r";; *) fout "$r (wanted: $w)"; grep -aiE "vaapi|libva|hwdec" $L/l | tail -5 | cut -c1-160;; esac; }
case ${1:-stand} in
stand) stand;;
speel) een "1080p by the card" $C/film-1080p.mp4 30 vaapi; een "1080p, back through memory" $C/film-1080p.mp4 15 vaapi-copy --hwdec=vaapi-copy; een "1080p by the processor" $C/film-1080p.mp4 15 no --hwdec=no;;
klein) een "2560x1440, too large for the card" $C/groot.mp4 5 no; een "10 bits" $C/tien.mp4 5 no; een "720p" $C/8-720p.mp4 5 vaapi; een "a small one, 176x144" $C/klein.mp4 5 vaapi; sudo -n dmesg | grep -iE "lockup|GPU reset|illegal|radeon.*error" | tail -5;;
*) sed -n 2,5p "$0";; esac; exit $f
