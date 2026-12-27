#!/bin/bash
# schijven-g5.sh: wait until the G5 answers, then show which disks it sees on its SATA ports (reads only)
cd ~/Work/poweros; for i in $(seq ${1:-60}); do timeout 4 tests/g5ssh true 2>/dev/null && break; sleep 1; done; date +%T
timeout 25 tests/g5ssh 'uptime; sudo dmesg | grep -E "ata[12][.:]|sd [0-9].*logical" | cut -c1-150; lsblk -o NAME,SIZE,MODEL,FSTYPE,LABEL,MOUNTPOINT | grep -v loop'
