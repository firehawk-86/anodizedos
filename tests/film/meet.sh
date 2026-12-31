# (on the G5, in ~/proef; MPV=another mpv, FILM=another film) meet.sh NAME SECONDS HOW OPTIONS...   HOW: none | nice N | rt   (lower priority for unpacking, or a fixed place in front for showing; only for this one player)
N=$1; T=$2; H=$3; shift 3; export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus MEET=/tmp/m-$N.txt
xset s off -dpms 2>/dev/null; ${MPV:-mpv} --no-resume-playback --script=$HOME/proef/meet.lua --length=$T --dump-stats=/tmp/st-$N.txt "$@" ${FILM:-$HOME/proef/zwaar1080.mp4} > /tmp/m-$N.log 2>&1 & P=$!; sleep 3.5
V=$(for t in /proc/$P/task/*; do [ "$(cat $t/comm)" = vo ] && echo ${t##*/}; done)
case $H in nice*) python3 - $P ${H#nice} <<'P'
import os,sys; p,n=sys.argv[1:]
for t in os.listdir(f"/proc/{p}/task"):
    c=open(f"/proc/{p}/task/{t}/comm").read()
    if c.startswith(("av:","dec/video")): os.setpriority(os.PRIO_PROCESS,int(t),int(n))
P
;; vo*) sudo -n python3 -c "import os,sys; os.setpriority(os.PRIO_PROCESS,int(sys.argv[1]),int(sys.argv[2]))" $V ${H#vo}
;; rt) sudo -n python3 -c "import os,sys; os.sched_setscheduler(int(sys.argv[1]),os.SCHED_RR,os.sched_param(5))" $V;; esac
[ -z "$TOON" ] || ps -L -o tid,ni,comm -p $P | awk "\$2!=0" | tr "\n" ";"; echo; sleep 1; a=$(cat /proc/$P/task/$V/schedstat); sleep $((T - 8)); b=$(cat /proc/$P/task/$V/schedstat); wait $P; xset s 300 300 +dpms 2>/dev/null
echo "$N: $(tail -1 $MEET) | show thread: $(echo $a $b | awk -v t=$((T-8)) '{printf "runs %.1f%%, waits for a processor %.1f%%", ($4-$1)/1e7/t, ($5-$2)/1e7/t}')"; gzip -f /tmp/st-$N.txt
