#!/bin/bash
# fotoproef.sh DISK [EXTRA folder]: the screenshot keys in the emulator, as somebody at the machine (tests/hand.py): a part, a window, everything, the Mac keys, F13, never mind; is the file right, is it on the clipboard, does the message come. Pictures tests/run/foto-*.png.
cd ~/Work/poweros; D=${1:?disk}; E=$2; export VM=pwr-foto VU=$(cut -d: -f1 tests/testaccount); W=$(cut -d: -f2- tests/testaccount); X=doel-foto; f=0
adm() { printf '%s\n' "$W" | tests/vssh "sudo -S -p '' $*"; }; H() { python3 tests/hand.py qmp-foto "$@"; }; g() { tests/vssh "export DISPLAY=:0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/\$(id -u)/bus; $1"; }; ok() { echo "ok   $*"; }; fout() { echo "FAIL $*"; f=1; }
podman run --rm -v $PWD:/work localhost/poweros-build qemu-img create -q -f qcow2 -b /work/tests/run/$D.qcow2 -F qcow2 /work/tests/run/$X.qcow2; QMP=qmp-foto RES=1280x800 bash tests/disk.sh $X | cut -c1-120
printf '%s ALL=(ALL) NOPASSWD: ALL\n' "$VU" | tests/vssh 'cat > /tmp/su'; adm "install -m 440 -o root -g root /tmp/su /etc/sudoers.d/proef"; [ -z "$E" ] || tar c --owner=0 --group=0 -C "$E" . | tests/vssh 'sudo -n tar x -C / --no-same-permissions -p'
for i in $(seq 14); do bash tests/typ.sh $VM password ret >/dev/null 2>&1; sleep 12; tests/vssh 'pgrep -x plank >/dev/null' && break; done; sleep 25
g 'cd ~; setsid xfce4-terminal --geometry=70x18+90+120 >/dev/null 2>&1 & sleep 14'; P='P=$(xdg-user-dir PICTURES); n() { ls -t "$P"/*20*.png 2>/dev/null | head -1; }; maat() { python3 -Ic "import struct,sys; print(*struct.unpack(\">II\", open(sys.argv[1],\"rb\").read(24)[16:]))" "$1"; }'
# one picture: NAME WHAT-IS-EXPECTED STEPS...
een() { local n=$1 wil=$2; shift 2; g "$P; n > /tmp/vorig"; H "$@"; sleep 6; r=$(g "$P; F=\$(n); [ \"\$F\" != \"\$(cat /tmp/vorig)\" ] || { echo none; exit; }; echo \"\$(maat \"\$F\") \$(timeout 9 xclip -selection clipboard -o -t image/png | cmp - \"\$F\" >/dev/null 2>&1 && echo clipboard) \$(pgrep -xc anodizedos-foto)\""); [[ "$r" =~ ^$wil$ ]] && ok "$n: $r" || fout "$n: $r (expected $wil)"; }
H !print +3 @400,300 =foto-kies; H "!esc" +1; een "Esc" none +1
een "drag a part" "301 201 clipboard 1" !print +3 "600,300>900,500" ; H =foto-meld; tests/vssh "cat \"\$(. ~/.config/user-dirs.dirs 2>/dev/null; ls -t \${XDG_PICTURES_DIR:-~/Pictures}/*20*.png | head -1)\"" > tests/run/foto-deel.png
een "click a window" "[0-9]+ [0-9]+ clipboard 1" !print +3 300,300; tests/vssh "cat \"\$(. ~/.config/user-dirs.dirs 2>/dev/null; ls -t \${XDG_PICTURES_DIR:-~/Pictures}/*20*.png | head -1)\"" > tests/run/foto-venster.png
# First Steps covers the right half of that Terminal: the picture must be the Terminal alone
b=$(magick tests/run/foto-venster.png -crop 300x200+240+120 +repage -depth 8 -format "%k" info:); [ "$b" = 1 ] && ok "a window half behind another one: whole" || fout "a window half behind another one: $b colours where one is expected"
een "click beside it" "1280 800 clipboard 1" !print +3 1100,600; een "Return" "1280 800 clipboard 1" !print +3 !ret; een "Mac keys, everything" "1280 800 clipboard 1" !meta_l-shift-3 +3
een "Mac keys, a part" "101 101 clipboard 1" !meta_l-shift-4 +3 "600,300>700,400"; een "key twice = never mind" none !print +3 !print
# Shift with 3 and 4 has another name on every keyboard (# on an American, § on a German one), and that is the name Xfce goes by
for l in fr de se gb us; do g "setxkbmap -layout $l; sleep 3; pkill -x anodizedos-foto; true"; H !meta_l-shift-3 +6; a=$(g 'pgrep -af "[a]nodizedos-foto scherm" | wc -l; pkill -x anodizedos-foto'); H !meta_l-shift-4 +3; b=$(g 'pgrep -xc anodizedos-foto'); H !esc +1; [ "$a$b" = 11 ] && ok "Mac keys on keyboard $l" || fout "Mac keys on keyboard $l: $a $b"; done
r=$(g 'xmodmap -pke 2>/dev/null | grep "^keycode 191 "'); echo "F13 is: $r"; g 'xfconf-query -c xfce4-keyboard-shortcuts -lv | grep foto'
r=$(g '/usr/bin/time -f %e true 2>&1; pkill -x anodizedos-foto; sleep 1; s=$(date +%s%N); timeout 20 anodizedos-foto scherm > /tmp/uit & while ! [ -s /tmp/uit ]; do sleep .05; done; echo "whole screen saved in $((($(date +%s%N) - s) / 1000000)) ms: $(cat /tmp/uit)"; ps -o rss= -C anodizedos-foto'); echo "$r"
podman stop -t 3 $VM >/dev/null; rm -f tests/run/$X.qcow2; [ $f = 0 ] && echo "SCREENSHOTS GOOD $(date +%T)" || echo "SCREENSHOTS NOT GOOD $(date +%T)"; exit $f
