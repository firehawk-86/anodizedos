#!/bin/bash
# proef.sh VM: the AirPort row and its helper in a running emulator (1.1.28 or newer, its disk is a throwaway layer): a made-up card 14e4:4320 rev 3; with and without internet
cd "$(dirname "$0")/../.."; export VU=$(cut -d: -f1 tests/testaccount) VM=${1:?name of the emulator}; W=$(cut -d: -f2- tests/testaccount)
r() { printf '%s\n' "$W" | timeout ${T:-100} tests/vssh "sudo -S -p '' $1"; }
tar c -C overlay usr/share/anodizedos/airport.py usr/local/sbin/anodizedos-pakket usr/local/bin/anodizedos-begin | timeout 30 tests/vssh 'cat > /tmp/ap.tar'
r "sh -c 'tar x --no-same-owner --no-overwrite-dir -C / -f /tmp/ap.tar; mkdir -p /tmp/pci/a; cd /tmp/pci/a; echo 0x14e4 > vendor; echo 0x028000 > class; echo 0x4320 > device; echo 0x03 > revision; chmod -R a+rX /tmp/pci; echo b43-fwcutter b43-fwcutter/install-unconditional boolean true | debconf-set-selections'"
H="env ANODIZEDOS_PCI=/tmp/pci /usr/local/sbin/anodizedos-pakket airport"; S="dpkg-query -W -f '\${Package} \${db:Status-Abbrev}\n' firmware-b43-installer b43-fwcutter 2>&1; ls /usr/lib/firmware/b43 2>/dev/null | wc -l"
echo "== no card:"; r "/usr/local/sbin/anodizedos-pakket airport" | tail -1
echo "== the site of the file cannot be reached:"; r "sh -c 'cp /etc/hosts /tmp/hosts.oud; echo 127.0.0.1 github.com >> /etc/hosts'"; s=$SECONDS; r "$H" | tail -1; echo "$((SECONDS-s)) s"; timeout 20 tests/vssh "$S"; r "sh -c 'dpkg --audit | wc -l; cp /tmp/hosts.oud /etc/hosts'"
echo "== with internet:"; s=$SECONDS; r "$H" | tail -2; echo "$((SECONDS-s)) s"; timeout 20 tests/vssh "$S"
