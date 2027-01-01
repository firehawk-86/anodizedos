#!/bin/bash
# team-ontmoet.sh beeld [CARD SIZE [LANG]] | regels : the first meeting with the figure of a graphics card (overlay/usr/lib/anodizedos/team-ontmoet), on the PC, on a hidden screen in a container without network.
#   beeld: pictures of the film, and what a picture costs (team-ontmoet.py); regels: when it comes and when not, sound, skipping, two monitors. Pictures in tests/run/ontmoet
if [ ! -d /work/overlay ]; then cd "$(dirname "$0")/.."; mkdir -p tests/run/ontmoet; exec podman run --rm --network none --name pwr-ontmoet-$$ -v "$PWD:/work:ro" -v "$PWD/tests/run/ontmoet:/uit" -v "$(command -v xprop):/usr/local/bin/xprop:ro" localhost/anodizedos-teamproef bash /work/tests/team-ontmoet.sh "$@"; fi
for i in share lib; do rm -rf /usr/$i/anodizedos; cp -a /work/overlay/usr/$i/anodizedos /usr/$i/; done; cp /work/overlay/usr/local/bin/anodizedos-team /usr/local/bin/
export HOME=/tmp/h XDG_RUNTIME_DIR=/tmp/run DISPLAY=:7 GDK_BACKEND=x11 NO_AT_BRIDGE=1 MODEL=PowerMac11,2 KERNEN=2 PCI=/tmp/pci; mkdir -p $HOME/.config/anodizedos $XDG_RUNTIME_DIR; C=$HOME/.config/anodizedos
kaart() { mkdir -p $PCI/1; echo 0x030000 > $PCI/1/class; echo 0x${1%:*} > $PCI/1/vendor; echo 0x${1#*:} > $PCI/1/device; }
scherm() { pkill xfwm4; pkill Xvfb; sleep .3; Xvfb :7 -noreset -screen 0 ${1}x24 >/dev/null 2>&1 & sleep 1; export DBUS_SESSION_BUS_ADDRESS=$(dbus-daemon --session --fork --print-address); xfwm4 >/dev/null 2>&1 & sleep 1.5; }
declare -A NR=([fx5200]=10de:0321 [6800]=10de:0040 [6600]=10de:0142 [7800]=10de:0092 [fx4500]=10de:009d [9600]=1002:4150 [9800]=1002:4e49 [x800]=1002:4a49 [x1900]=1002:7249 [hd5770]=1002:68b8)
if [ "$1" = beeld ]; then
  export LANG=${4:-en_US.UTF-8} LC_ALL=${4:-en_US.UTF-8}; kaart ${NR[${2:-hd5770}]}; scherm ${3:-1920x1080}; exec python3 /work/tests/team-ontmoet.py /uit/${2:-hd5770}-${3:-1920x1080}-${LANG%%_*} 0.2 0.3 1.2 1.3 1.5 2.15 2.2 2.4 2.78 3.2 3.4 4.02 4.15 4.4 4.7 5.2 5.6 6.45 6.9 9
fi
[ "$1" = regels ] || { sed -n '2,4p' "$0"; exit 1; }
F=0; goed() { if eval "$2"; then echo "good: $1"; else echo "WRONG: $1 [$2]"; F=1; fi; }; L=/tmp/log; P=/usr/lib/anodizedos; mkdir -p /tmp/bin $HOME/.config/gtk-3.0; export PATH=/tmp/bin:$PATH LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 CMDLINE=/tmp/cmdline; echo "root=/dev/sda3 quiet" > $CMDLINE
# stand-ins: no waiting, a message that is answered at once, and sound programs that only write down what they are asked
printf '#!/bin/sh\nexec /bin/sleep .05\n' > /tmp/bin/sleep; printf '#!/bin/sh\necho "MESSAGE $*" >> /tmp/log; printf "1\\ngoed\\n"\n' > /tmp/bin/notify-send; printf '#!/bin/sh\necho "SOUND $*" >> /tmp/log; exec /bin/sleep 30\n' > /tmp/bin/pw-play; printf '#!/bin/sh\ncat /tmp/volume\n' > /tmp/bin/wpctl; chmod +x /tmp/bin/*; W() { /bin/sleep $1; }
scherm 1280x1024; mv $P/team-ontmoet $P/echt; printf '#!/bin/sh\necho SCREEN >> /tmp/log; exit ${STUK:-0}\n' > $P/team-ontmoet; chmod +x $P/team-ontmoet; console() { xprop -root -f XFree86_VT 32i -set XFree86_VT 7; xprop -root -f XFree86_has_VT 32i -set XFree86_has_VT $1; }; console 1
login() { : > $L; dash $P/team-kijk $1 2>>/tmp/fouten; }; komt="grep -q SCREEN $L"; komtniet="! grep -q SCREEN $L"; lijst="$C/team-ontmoet"; nieuw() { : > $lijst; }; oud() { rm -f $lijst; }   # nieuw: somebody who has met nobody yet; oud: the list is not there, as after an update
kaart 1002:7249; login; goed "First Steps still to come: nothing" "$komtniet && [ ! -s $lijst ]"
echo 1 > $C/begin; echo "dualcore x1900 X1900 red panda" > $C/team; login; goed "update from 1.1.32 with the same card: nothing, and the card is known" "$komtniet && [ \"\$(cat $lijst)\" = x1900 ]"; login; goed "nor at the next login" "$komtniet"
oud; rm $C/team; login; goed "update from a version without the team: nothing, and the card is known" "$komtniet && [ \"\$(cat $lijst)\" = x1900 ]"; echo "dualcore x1900 X1900 red panda" > $C/team
oud; kaart 10de:0142; login; goed "update and another card at the same time: the screen" "$komt && [ \"\$(paste -sd' ' $lijst)\" = 'x1900 6600' ]"; kaart 1002:7249; echo "dualcore x1900 X1900 red panda" > $C/team
oud; login eerste; goed "first installation: the screen" "$komt && [ \"\$(cat $lijst)\" = x1900 ]"; login; goed "only once" "[ ! -s $L ]"
oud; console 0; login eerste; goed "first installation, the screen is not free" "$komtniet && [ ! -s $lijst ]"; console 1; login; goed "then at the next login" "$komt"
nieuw; STUK=1 login; goed "the program fails: it was tried" "$komt"; login; goed "and it does not come back" "$komtniet"
kaart 1002:7244; login; goed "another card of the same family: nothing" "$komtniet"; kaart 1002:ffff; login; goed "a card without a figure: nothing" "$komtniet"
kaart 10de:0142; login; goed "another card: the screen first, then the message" "[ \"\$(cut -d' ' -f1 $L | paste -sd' ')\" = 'SCREEN MESSAGE' ] && grep -q 6600 $lijst"
kaart 1002:7249; login; goed "the old card back: only the message" "$komtniet && grep -q MESSAGE $L"
nieuw; echo uit > $C/team-keuze; login; goed "team switched off: nothing, and not in the list" "$komtniet && [ ! -s $lijst ]"; rm $C/team-keuze
niet() { goed "$1: nothing, and not in the list" "$komtniet && [ ! -s $lijst ]"; }
echo "boot=live quiet" > $CMDLINE; login; niet "live system"; echo quiet > $CMDLINE; SSH_CONNECTION="1 2 3 4" login; niet "through ssh"; xprop -root -remove XFree86_VT; xprop -root -remove XFree86_has_VT; login; niet "remote or nested X server"; console 0; login; niet "another session is on the screen"; console 1
bash -c 'exec -a "python3 /usr/local/bin/anodizedos-begin" /bin/sleep 60' & b=$!; W .3; login; niet "First Steps is open"; kill $b; W .2
python3 -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk; w = Gtk.Window(); w.fullscreen(); w.show(); Gtk.main()' 2>/dev/null & b=$!; W 1.5; login; niet "a program on the full screen"; kill $b; W .5
login; goed "at the next login all is free: the screen" "$komt"; nieuw; rm -f $C/team; login eerste; goed "right after First Steps: the screen, and no question a second time" "$komt && ! grep -q MESSAGE $L"
# the program itself
mv $P/echt $P/team-ontmoet; instel() { printf "[Settings]\ngtk-enable-event-sounds=$1\ngtk-enable-animations=$2\n" > $HOME/.config/gtk-3.0/settings.ini; echo "$3" > /tmp/volume; }
loopt() { pgrep -f "python3 $P/team-ontmoet" > /dev/null; }; open() { : > $L; nice $P/team-ontmoet 2>>/tmp/fouten & for i in $(seq 60); do W .05; xdotool search --onlyvisible --name "New team member" > /dev/null 2>&1 && break; done; W ${1:-1}; }
weg() { for i in $(seq 40); do loopt || { echo "  gone after $((i * 25 - 25)) ms at most"; return 0; }; W .025; done; return 1; }
instel 1 1 "Volume: 0.40"; open; goed "sounds on: the alarm" "grep -q 'SOUND.*alarm.oga' $L"; $P/team-ontmoet; goed "a second one at the same time does not start" "[ \$(pgrep -fc 'python3 $P/team-ontmoet') = 1 ]"; xdotool key space; goed "a key ends it" weg; goed "and the sound with it" "! pgrep -f 'sleep 30' > /dev/null"
instel 1 1 "Volume: 0.40 [MUTED]"; open; goed "output muted: no alarm" "! grep -q SOUND $L"; xdotool mousemove 640 512 click 1; goed "a click ends it" weg
instel 1 1 "Volume: 0.00"; open .3; goed "volume at nothing: no alarm" "! grep -q SOUND $L"; xdotool key Escape; goed "Escape in the first second ends it" weg; instel 0 1 "Volume: 0.40"; open; goed "sounds of the desktop off (as AnodizedOS comes): the alarm all the same" "grep -q 'SOUND.*alarm.oga' $L"
a=$(date +%s%N); wait $!; e=$(( ($(date +%s%N) - a) / 1000000 )); goed "it ends by itself, after $e ms more, without an error" "[ $? = 0 ] && [ $e -gt 7000 ] && [ $e -lt 10000 ]"
instel 1 0 "Volume: 0.40"; open 2; import -window root /uit/stil-1.png; W 2; import -window root /uit/stil-2.png; goed "animations off: one still picture, no alarm" "cmp -s /uit/stil-1.png /uit/stil-2.png && ! grep -q SOUND $L"; xdotool key a; goed "a key ends that too" weg
instel 0 1 "Volume: 0.40"; nieuw; anodizedos-team ontmoet 2>>/tmp/fouten & W 1.5; goed "anodizedos-team ontmoet shows it, and the card is in the list" "loopt && grep -q x1900 $lijst"; xdotool key a; weg
goed "no errors or warnings so far" "[ ! -s /tmp/fouten ]"; cp $P/team-ontmoet $P/echt; sed -i 's/^    def vriend(s, c, x):/&\n        raise ValueError("trial")/' $P/team-ontmoet; instel 1 1 "Volume: 0.40"; open 1; goed "an error halfway: first the screen" loopt; W 3.5; goed "and then it is gone, the sound too" "! loopt && ! pgrep -f 'sleep 30' > /dev/null && grep -q trial /tmp/fouten"; mv $P/echt $P/team-ontmoet; : > /tmp/fouten; instel 0 1 "Volume: 0.40"
echo uit > $C/team-keuze; goed "switched off: anodizedos-team ontmoet only says so" "! anodizedos-team ontmoet 2>&1 | grep -q Trace && ! loopt"; rm $C/team-keuze
scherm 2304x1024; xrandr --setmonitor '*een' 1280/338x1024/270+0+0 screen; xrandr --setmonitor twee 1024/270x768/203+1280+0 none; pkill xfwm4; W .5; xfwm4 >/dev/null 2>&1 & W 1; open 5; xrandr --listmonitors | tail -2; xdotool search --onlyvisible --name 'New team member' getwindowgeometry; import -window root /uit/twee.png; goed "two monitors: only on the first" "xdotool search --onlyvisible --name 'New team member' getwindowgeometry | tr -d '\n' | grep -q 'Position: 160,242.*Geometry: 960x540' && [ \$(magick /uit/twee.png -crop 1024x1024+1280+0 +repage -unique-colors -format %w info:) = 1 ]"; xdotool key a; weg
scherm 2560x1600; export GDK_SCALE=2; open 7; unset GDK_SCALE; import -window root /uit/dubbel.png; goed "double points: just as large" "xdotool search --onlyvisible --name 'New team member' getwindowgeometry | grep -q 1920x1080"; xdotool key a; weg
goed "no errors or warnings" "[ ! -s /tmp/fouten ]"; cat /tmp/fouten | head; [ $F = 0 ] && echo "ALL GOOD"; exit $F
