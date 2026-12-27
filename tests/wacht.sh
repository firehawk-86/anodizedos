#!/bin/bash
# wacht.sh PAGE#HASH THREADS: ffwacht-g5.sh on the G5 under the shared lock; raw lines land in build/meting/
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
tar cf - -C tests ffwacht-g5.sh sv.py -C snelheid vid.html yt.html | timeout 9 tests/g5ssh 'cd /tmp/kan && tar xf -' 9>&-; timeout 65 tests/g5ssh "bash /tmp/kan/ffwacht-g5.sh '$1' ${3:-90} '$2'" 9>&-; timeout 6 tests/g5ssh 'cat /tmp/kan/meet.txt /tmp/kan/uit.txt' 9>&-; timeout 9 tests/g5ssh 'cd /tmp/kan; tar cf - wacht-*.txt' 9>&- > build/meting/wacht.tar
