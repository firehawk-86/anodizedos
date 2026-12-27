#!/bin/bash
# herstart-g5.sh: restart the live G5 over ssh (needs the owner's yes each time) and wait until it answers again. Works with a hung X, because it does not wait for programs. The stick must be read-only.
cd "$(dirname "$0")/.."; exec 9>build/g5.lock; flock -w 280 9 || { echo "no turn"; exit 1; }
timeout 8 tests/g5ssh 'findmnt -no OPTIONS /run/live/medium' 9>&- | grep -q '^ro' || { echo "STOP: the stick is not read-only"; exit 1; }
B=$(timeout 8 tests/g5ssh 'cat /proc/sys/kernel/random/boot_id' 9>&-); echo "restart $(date +%T)"
timeout 6 tests/g5ssh 'sync; sudo sh -c "echo s > /proc/sysrq-trigger; sleep 1; echo b > /proc/sysrq-trigger"' 9>&-; s=$SECONDS
while [ $((SECONDS-s)) -lt 540 ]; do sleep 5; N=$(timeout 6 tests/g5ssh 'cat /proc/sys/kernel/random/boot_id' 2>/dev/null 9>&-); [ -n "$N" ] && [ "$N" != "$B" ] && { echo "BACK after $((SECONDS-s)) s"; exit 0; }; done; echo "NOT BACK after $((SECONDS-s)) s"; exit 1
