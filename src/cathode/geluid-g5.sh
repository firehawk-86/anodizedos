#!/bin/bash
# geluid-g5.sh: (on the G5, unlocked screen) records what goes to the speakers: while a film (local, a tone of 330 Hz) is in sight, and after going back to the list. Prints loudness and pitch.
cd ~/proef/cathode/meet; P=$(pgrep -u $UID -x xfce4-session | head -1); [ -n "$P" ] || { echo "nobody is logged in on the screen"; exit 1; }; . <(sed -n '/^while IFS/,/^toets()/p' ../meet-g5.sh | grep -v GetActive); export CATHODE_HULP=$PWD/../proef-zoek CATHODE_FILM=$PWD/../film
hoor() { timeout 3 pw-record -P '{ stream.capture.sink=true }' $1.wav 2>/dev/null; python3 - $1 <<'P'
import wave, array, sys
w = wave.open(sys.argv[1] + ".wav"); a = array.array("h", w.readframes(w.getnframes()))[::w.getnchannels()]   # wave gives the numbers in the order of this processor already
a = a[len(a) // 3:]; n = sum(1 for x, y in zip(a, a[1:]) if x < 0 <= y); print(f"{sys.argv[1]}: loudest {max(map(abs, a))} of 32768, pitch {n * w.getframerate() / len(a):.0f} Hz")
P
}
printf '[Cathode]\nhoogte=720\nvolume=60\n' > inst/cathode.ini; : > uit.txt; cathode "https://youtu.be/WhWc3b3KhnY" >> uit.txt 2>&1 & for i in $(seq 100); do grep -q "stap 3" uit.txt && break; sleep .1; done; W=$(xdotool search --onlyvisible --class cathode | tail -1); sleep 1
hoor film; toets Escape; sleep 1; a=$(laatste 'request_id.:7' 'data.:[0-9.]*'); hoor lijst; echo "place in the film: $a, later $(laatste 'request_id.:7' 'data.:[0-9.]*')"; toets ctrl+w; sleep 1.5; pgrep -x "cathode|mpv" || echo "closed"
