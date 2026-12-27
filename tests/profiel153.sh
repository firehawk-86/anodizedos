#!/bin/bash
# profiel153.sh NAME SECONDS [again]: (in container pwr-start, a PC) start Debian's firefox-esr of the same version with our skel + settings and Firefox's own profiler -> /tmp/pr/NAME.json. POL = other policies.json
N=$1; H=/tmp/pr/home-$N; mkdir -p /tmp/pr /etc/firefox/policies; cp ${POL:-/work/overlay/etc/firefox/policies/policies.json} /etc/firefox/policies/policies.json
[ "$3" = again ] || { rm -rf $H; mkdir -p $H; cp -a ${SKELPC:-/tmp/skelpc}/. $H/; [ -n "$SKEL2" ] && cp -a $SKEL2/. $H/; }
# Debian's build has another install id: let it use our profile
P=$H/.mozilla/firefox; [ -n "$UJS" ] && echo "$UJS" > $P/poweros.default/user.js
pgrep Xvfb >/dev/null || { Xvfb :5 -screen 0 1920x1200x24 >/dev/null 2>&1 & sleep 1; }
mkdir -p /tmp/pr/up; export MOZ_UPLOAD_DIR=/tmp/pr/up HOME=$H DISPLAY=:5 MOZ_PROFILER_STARTUP=1 MOZ_PROFILER_STARTUP_FEATURES=js,stackwalk,cpu,processcpu MOZ_PROFILER_STARTUP_FILTERS=GeckoMain,DOM,StreamTrans MOZ_PROFILER_STARTUP_INTERVAL=1 MOZ_PROFILER_STARTUP_ENTRIES=30000000 MOZ_PROFILER_SHUTDOWN=/tmp/pr/$N${3:+-2}.json
[ -n "$NOPROF" ] && unset MOZ_PROFILER_STARTUP MOZ_PROFILER_SHUTDOWN
taskset -c ${CPUS:-0-1} firefox-esr --no-remote --profile $P/poweros.default file:///work/tests/snelheid/leeg.html > /tmp/pr/$N.log 2>&1 & f=$!
sleep $2; cat /proc/$f/stat | awk '{print "main process", ($14+$15)/100, "s"}'; if [ -z "$NOPROF" ]; then rm -f /tmp/pr/up/*; kill -USR2 $f; for i in $(seq 40); do sleep .5; ls /tmp/pr/up/*.json >/dev/null 2>&1 && [ $i -gt 4 ] && a=$(stat -c %s /tmp/pr/up/*.json) && sleep 1 && [ "$a" = "$(stat -c %s /tmp/pr/up/*.json)" ] && break; done; mv /tmp/pr/up/*.json /tmp/pr/$N${3:+-2}.json; fi; kill -9 $f; pkill -9 firefox-esr; ls -la /tmp/pr/$N${3:+-2}.json | cut -c20-
