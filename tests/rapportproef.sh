#!/bin/bash
# rapportproef.sh: does rapport-schoon take private facts out of a report and leave the rest? Made-up log, 1 s, no emulator. On a real Mac: make a report and look for its own serial number, addresses and names.
cd "$(dirname "$0")/.."; D=$(mktemp -d); f=0; cat > $D/log.txt <<'L'
mymac NetworkManager[500]: starting connection 'Family Example 5G' (11111111-2222-3333-4444-555555555555) dev-disk-by\x2duuid-11111111\x2d2222\x2d3333\x2d4444\x2d555555555555.swap
Config: added 'ssid' value 'Family Example 5G' associate with 00:14:51:ab:cd:ef (SSID='Family Example 5G' freq=2437 MHz)
leased 10.0.0.12 and fe80::214:51ff:feab:cdef from 10.0.0.1, DNS 2001:db8::1, time 12:34:56, PCI 0001:05:04.0, X.Org X Server 1.21.1.22, kernel 7.3.11
usb 1-1: SerialNumber: ABC123456 / Device Serial Number 00-14-51-ff-fe-ab-cd-ef / mail someone@example.org / unit user@1000.service / addr 0xfa402000
fw0: GUID 001451fffeabcdef, S800 / Serial: 8250/16550 driver
[    45.1] (II) RADEON(0): 	00ffffffffffff0006101c9200000000
L
python3 -I overlay/usr/lib/anodizedos/rapport-schoon $D; t=$(cat $D/log.txt); rm -rf $D
for w in "Family" "11111111" "10.0.0." "fe80" "2001:db8" "14:51" "14-51" "ABC123456" "someone@" "001451fffe" "00ffffffffffff"; do grep -qF -- "$w" <<< "$t" && { echo "FAIL still there: $w"; f=1; }; done
for w in "12:34:56" "0001:05:04.0" "1.21.1.22" "7.3.11" "user@1000.service" "0xfa402000" "8250/16550" "freq=2437"; do grep -qF -- "$w" <<< "$t" || { echo "FAIL gone: $w"; f=1; }; done
[ "$(grep -o 'UUID-[0-9]*' <<< "$t" | sort -u | wc -l)" = 1 ] || { echo "FAIL the same number is not recognised"; f=1; }
[ $f = 0 ] && echo "ok   report: 11 private facts out, 8 useful ones kept"; exit $f
