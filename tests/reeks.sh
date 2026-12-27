#!/bin/bash
# reeks.sh FILE [ENV...]: run the measurements in FILE (lines as in reeks-g5.sh) on the G5 under the shared lock and print the result
cd "$(dirname "$0")/.."; R=$1; shift; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
timeout 8 tests/g5ssh 'cat > /tmp/kan/reeks.txt' < "$R" 9>&-; timeout 8 tests/g5ssh "cd /tmp/kan; rm -f reeks.uit; $* setsid nohup bash reeks-g5.sh > reeks.log 2>&1 < /dev/null &" 9>&-
for i in $(seq 60); do sleep 4; timeout 6 tests/g5ssh 'grep -q KLAAR /tmp/kan/reeks.uit' 9>&- && break; done; timeout 6 tests/g5ssh 'cat /tmp/kan/reeks.uit; uptime' 9>&-
