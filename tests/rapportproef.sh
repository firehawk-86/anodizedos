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
# names that the Mac knows itself, in messages of every kind; the last lines are of a network, keyboard and disk that it does not know
W=$(mktemp -d); mkdir -p $W/etc/NetworkManager/system-connections $W/var/lib/bluetooth/A/B $W/proc
printf "[connection]\nid=Emma's Café\n[wifi]\nssid=69;109;109;97;39;115;32;67;97;102;195;169;\n" > $W/etc/NetworkManager/system-connections/a.nmconnection; printf '[connection]\nid=Wired connection 1\n' > $W/etc/NetworkManager/system-connections/b.nmconnection
printf "[General]\nName=Emma's Keyboard\nAlias=Keyboard\n" > $W/var/lib/bluetooth/A/B/info
printf 'UUID=1 / ext4 defaults 0 1\nattic.lan:/tank/letters /media/letters nfs rw 0 0\n//attic.lan/Family\\040Films /media/Family\\040Films cifs rw 0 0\n' > $W/etc/fstab; echo '/dev/sdb1 /media/power/EMMA-USB vfat rw 0 0' > $W/proc/mounts
cat >> $D/log.txt <<'L'
<info> policy: set 'Emma's Café' (wlan0) as default for IPv4 routing and DNS
<info> audit: op="connection-activate" uuid="11111111-2222-3333-4444-555555555555" name="Emma's Café" pid=900 uid=1000 result="success"
wlan0: SME: Trying to authenticate with 00:14:51:ab:cd:ef (SSID='Emma's Caf\xc3\xa9' freq=2437 MHz)
input: Emma's Keyboard as /devices/virtual/misc/uhid/0005:05AC:0255.0001/input/input5
(II) config/udev: Adding input device Emma's Keyboard (/dev/input/event5), Wired connection 1, a USB Keyboard
Mounting media-letters.mount - /media/letters... media-Family\x20Films.automount
nfs: server attic.lan not responding, still trying; attic.lan:/tank/letters
CIFS: Attempting to mount //attic.lan/Family Films; VFS: \\attic.lan\Family Films
/media/power/EMMA-USB is full
<info> policy: set 'Neighbour's Net' (wlan0) as default; device (wlan0): Activation: (wifi) access point 'Neighbour's Net' has security
<info> audit: op="connection-add-activate" name="Neighbour's Net" pid=900 result="success"
hid-generic 0005:05AC:0255.0001: input,hidraw0: BLUETOOTH HID v0.50 Keyboard [Neighbour's Keyboard] on 00:14:51:ab:cd:ef
input: Neighbour's Keyboard as /devices/virtual/misc/uhid/0005:05AC:0255.0002/input/input6
input: Logitech USB Mouse as /devices/pci0001:01/0001:01:0b.0/usb3/3-1
Mounted /dev/sdc1 at /media/power/Neighbour Disk on behalf of uid 1000
dhcp4 (eth0): option host_name => 'neighbourmac'
L
RAPPORT_ROOT=$W python3 -I overlay/usr/lib/anodizedos/rapport-schoon $D; t=$(cat $D/log.txt); rm -rf $D $W; [ -z "$ZIEN" ] || echo "$t"
for w in "Family" "11111111" "10.0.0." "fe80" "2001:db8" "14:51" "14-51" "ABC123456" "someone@" "001451fffe" "00ffffffffffff" "Emma" "EMMA" "Caf" "attic" "letters" "Films" "eighbour"; do grep -qiF -- "$w" <<< "$t" && { echo "FAIL still there: $w"; f=1; }; done
for w in "12:34:56" "0001:05:04.0" "1.21.1.22" "7.3.11" "user@1000.service" "0xfa402000" "8250/16550" "freq=2437" "Wired connection 1" "a USB Keyboard" "Logitech USB Mouse" "/dev/input/event5" "HID v0.50 Keyboard" "wlan0" "not responding"; do grep -qF -- "$w" <<< "$t" || { echo "FAIL gone: $w"; f=1; }; done
[ "$(grep -o 'UUID-[0-9]*' <<< "$t" | sort -u | wc -l)" = 1 ] || { echo "FAIL the same number is not recognised"; f=1; }
[ $f = 0 ] && echo "ok   report: 18 private facts out, 15 useful ones kept"; exit $f
