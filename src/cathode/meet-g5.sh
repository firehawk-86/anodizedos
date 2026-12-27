#!/bin/bash
# meet-g5.sh: (on the G5, in the owner's session, over ssh) starts Cathode, searches, plays films and measures: time to the window, to the results, to the picture; load of both processors; lost pictures; sound. Pictures and numbers in ~/proef/cathode/meet. About two and a half minutes, with sound. Uses its own list and settings, not those of the owner.
cd ~/proef/cathode && mkdir -p meet/data meet/inst && cd meet; P=$(pgrep -u $UID -x xfce4-session | head -1); [ -n "$P" ] || { echo "nobody is logged in on the screen"; exit 1; }
while IFS= read -r -d '' v; do case $v in DISPLAY=*|DBUS_SESSION*|XDG_*|GSK_*|GTK_*|GDK_*|MOZ_*|QT_*|LANG=*|LC_*|XAUTHORITY=*) export "$v" ;; esac; done < /proc/$P/environ; set -a; . /etc/environment.d/60-anodizedos.conf; set +a
[ "$1" = achter ] || { busctl --user call org.xfce.ScreenSaver /org/xfce/ScreenSaver org.xfce.ScreenSaver GetActive 2>/dev/null | grep -q true && { echo "the screensaver is on or the screen is locked: a measurement says nothing now (\"achter\" measures what can be measured behind it)"; exit 1; }; }
export XDG_DATA_HOME=$PWD/data XDG_CONFIG_HOME=$PWD/inst CATHODE_PRAAT=1; ms() { echo $(($(date +%s%N)/1000000)); }; W=
stand() { local n=0 p; for p in $(pgrep -x "$1"); do set -- $(sed 's/.*) //' /proc/$p/stat 2>/dev/null); n=$((n+${12:-0}+${13:-0})); done; echo $n; }
laatste() { grep "$1" uit.txt | tail -1 | grep -oE "$2" | tail -1; }
foto() { import -window root "$1.png" 2>/dev/null || xfce4-screenshooter -f -s "$PWD/$1.png" 2>/dev/null; }
toets() { [ "$(xdotool getactivewindow)" = "$W" ] || xdotool windowactivate --sync $W; [ "$(xdotool getactivewindow)" = "$W" ] && xdotool key $1 || echo "window not in front, key $1 not sent"; }
begin() { printf '[Cathode]\nhoogte=%s\nvolume=%s\n' $1 ${VOLUME:-60} > inst/cathode.ini; : > uit.txt; T0=$(ms); cathode >> uit.txt 2>&1 & for i in $(seq 250); do W=$(xdotool search --onlyvisible --class cathode 2>/dev/null | tail -1); [ -n "$W" ] && break; sleep .02; done; echo "window after $(($(ms)-T0)) ms"; sleep 3; }
sluit() { toets ctrl+w; sleep 1.5; pgrep -x cathode >/dev/null && echo "did not close"; }
last() {   # NAME SECONDS: the load while a film plays
    local c m x h t d0 d1 a; d0=$(laatste 'request_id.:5' '[0-9]+,"request' | tr -dc 0-9); a=($(head -1 /proc/stat)); c=$(stand cathode) m=$(stand mpv) x=$(stand Xorg) h=$(stand xfwm4); local b=${a[4]} s=0; for t in "${a[@]:1:8}"; do s=$((s+t)); done; sleep $2
    a=($(head -1 /proc/stat)); local s2=0; for t in "${a[@]:1:8}"; do s2=$((s2+t)); done; d1=$(laatste 'request_id.:5' '[0-9]+,"request' | tr -dc 0-9)
    awk -v n="$1" -v s=$2 -v i=$((a[4]-b)) -v t=$((s2-s)) -v c=$(($(stand cathode)-c)) -v m=$(($(stand mpv)-m)) -v x=$(($(stand Xorg)-x)) -v h=$(($(stand xfwm4)-h)) -v d=$((${d1:-0}-${d0:-0})) 'BEGIN { printf "%-26s both processors %2d%% busy; of one processor: mpv %d%%, Cathode %.1f%%, Xorg %d%%, xfwm4 %d%%; lost pictures %d in %d s\n", n, 100-100*i/t, m/s, c/s, x/s, h/s, d, s }'; }
film() { local t=$(ms) a b; cathode "https://youtu.be/$1"; for i in $(seq 150); do grep -q "stap 3" <(awk -v t=$t '$1 >= t' uit.txt) && break; sleep .1; done; for n in 1 2 3; do b=$(awk -v t=$t -v n=$n '$1 >= t && $2 == "stap" && $3 == n { print $1; exit }' uit.txt); printf 'step %d after %s ms; ' $n ${b:+$((b-t))}; done; echo; [ -n "$b" ] || { echo "the film does not play: $(grep -o '"fout": "[a-z]*"' uit.txt | tail -1)"; sluit; exit 1; }; sleep ${2:-4}; }
if [ "$1" = achter ]; then   # behind a locked screen: no keys, no sound, a local film; drawing speed is not known this way
    VOLUME=0; export CATHODE_HULP=$PWD/../proef-zoek CATHODE_FILM=${2:-$HOME/proef/proef720.mp4}; begin 720; t=$(ms); cathode "power mac g5"; sleep 4; echo "results after $(($(awk -v t=$t '$1 >= t && /page:/ { print $1; exit }' uit.txt)-t)) ms, last picture after $(($(awk -v t=$t '$1 >= t && /picture/ { l = $1 } END { print l }' uit.txt)-t)) ms"; import -window $W achter-zoeken.png
    film WhWc3b3KhnY 3; last "local 720p, behind the lock" 12; import -window $W achter-film.png; ps -o rss,comm -C cathode,mpv; wmctrl -ic $W; sleep 1.5; pgrep -x cathode >/dev/null && echo "did not close"; pgrep -x mpv >/dev/null && echo "mpv still there"; grep -v -E "mpv:|zoek:|picture" uit.txt | cut -c1-200 | tail -12; exit; fi
[ "$1" != lokaal ] || export CATHODE_HULP=$PWD/../proef-zoek CATHODE_FILM=$PWD/../film   # nothing is asked of yt-dlp
begin 720; t=$(ms); cathode "power mac g5"; sleep 4; echo "results after $(($(awk -v t=$t '$1 >= t && /page:/ { print $1; exit }' uit.txt)-t)) ms, last picture after $(($(awk -v t=$t '$1 >= t && /picture/ { l = $1 } END { print l }' uit.txt)-t)) ms"; foto zoeken
film WhWc3b3KhnY 5; last "720p, 24 a second, window" 12; foto venster; (timeout 5 pw-record -P '{ stream.capture.sink=true }' geluid.wav 2>/dev/null); python3 - <<'P'
import wave, array, sys
try:
    w = wave.open("geluid.wav"); a = array.array("h", w.readframes(w.getnframes())); print("sound: loudest %d of 32768, %.1f s" % (max(map(abs, a), default=0), w.getnframes() / w.getframerate()))
except Exception as e: print("sound not measured:", e)
P
toets f; sleep 4; last "720p, 24 a second, full" 10; foto vol; toets Escape; sleep 1; toets Escape; sleep 2; last "only sound, list in sight" 6; foto strook
film aqz-KE-bpKQ 5; last "720p, 60 a second, window" 10; toets f; sleep 4; last "720p, 60 a second, full" 10; toets Escape; sleep 1; sluit
begin 480; film aqz-KE-bpKQ 5; last "480p, 30 a second, window" 8; sluit; grep -E "WARNING|CRITICAL" uit.txt | sort | uniq -c | head
