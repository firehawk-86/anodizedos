#!/bin/bash
# dok-met-film.sh FILM NICE [ROUNDS] [mpv option, --speed=2 fills the processor]: (on the G5, use speler-op-g5.sh) smoothness of the dock WHILE a film plays in a window, in turns with the normal priority of Xorg/xfwm4/plank and with NICE; also the dropped pictures of the film. Puts the priority back to 0.
F=$1 N=$2; [ "$4" = --speed=2 ] && L=26; while IFS= read -r -d '' e; do export "$e"; done < /proc/$(pgrep -x xfce4-panel | head -1)/environ; cd /tmp/spelers
zet(){ for p in $(pgrep -x Xorg) $(pgrep -x xfwm4) $(pgrep -x plank); do for t in /proc/$p/task/*; do sudo renice -n $1 -p ${t##*/} >/dev/null 2>&1; done; done; }
trap 'zet 0' EXIT
for r in $(seq ${3:-2}); do for n in 0 $N; do zet $n; rm -f log-dok.txt
/usr/local/bin/mpv --loop-file=inf --length=${L:-13} --no-terminal --geometry=1280x720+300+150 --log-file=log-dok.txt --script=/tmp/spelers/tel.lua $4 "$F" >/dev/null 2>&1 </dev/null & p=$!
sleep 4; echo "== priority $n"; timeout 11 python3 /tmp/kan/dokbeeld.py 2>&1 | tail -4; sleep .5; kill $p; wait $p 2>/dev/null; grep -h TEL log-dok.txt | tail -1 | grep -o "time .*" | cut -c1-160; done; done
