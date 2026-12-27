#!/bin/bash
# warm153pc.sh SECONDS: (in container pwr-start) one complete first start without the profiler, closed tidily -> /tmp/pr/home-w
rm -rf /tmp/pr/home-w; mkdir -p /tmp/pr/home-w; cp -a ${SKELPC:-/tmp/skelpc}/. /tmp/pr/home-w/; export HOME=/tmp/pr/home-w DISPLAY=:5; pgrep Xvfb >/dev/null || { Xvfb :5 -screen 0 1920x1200x24 >/dev/null 2>&1 & sleep 1; }
firefox-esr --no-remote --profile $HOME/.mozilla/firefox/poweros.default file:///work/tests/snelheid/leeg.html > /tmp/pr/w.log 2>&1 & f=$!; sleep $1; kill -TERM $f; for i in $(seq 40); do kill -0 $f 2>/dev/null || { echo "closed after $i half seconds"; break; }; sleep .5; done; kill -9 $f 2>/dev/null; true
