. /tmp/aud/omgeving.sh; pkill -x audacity; sleep 1; schoon; proef
m() { a=$(tik audacity) x=$(tik Xorg); sleep 6; echo "$1: audacity $(( ($(tik audacity)-a)/6 ))% Xorg $(( ($(tik Xorg)-x)/6 ))%"; }
open; python3 tijd.py "Import2: Filename=$D/lang.flac" >/dev/null; sleep 1; m "nothing playing"
timeout 24 pw-record -P "{ stream.capture.sink=true }" --target proef --rate 44100 --channels 2 --format s16 begin4.wav >/dev/null 2>&1 & sleep 1.5
python3 tijd.py "SelectTime: Start=10 End=20" "DefaultPlayStop:" >/dev/null; sleep 1; m "playing"; ffmpeg -v error -y -f x11grab -video_size 1920x1200 -i :0 -frames:v 1 speelt.png; sleep 5
python3 tijd.py "SelectTime: Start=10 End=13" "DefaultPlayStop:" >/dev/null; wait; echo KLAAR
