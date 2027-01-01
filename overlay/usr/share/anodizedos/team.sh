#!/bin/sh
# team.sh [vechter|kaart|namen|kort|regel|alles]: which two figures of the G5 family belong to this Mac: a fighter for the processors, a mate for the graphics card. Only reads.
# bash.sh reads this file and calls __ao_team itself. So, like weetje.sh: plain sh, no program is started. An unknown card gives no mate, never a wrong one.
# Off for everything: the word uit in ~/.config/anodizedos/team-keuze (anodizedos-team uit). TOCH=1: answer all the same, for the windows where it is switched on again.
# Answers: TV and TK (names of the pictures), TN (fighter) and TM (mate) in words, TD (the mate without the name of the card), TZ (their sentence)
__ao_team() {
 TV= TK= TN= TM= TD= TZ=; [ -d "${TEAM:-/usr/share/anodizedos}/team" ] || return 0   # no pictures (package anodizedos-team): no team
 [ -z "$TOCH" ] && { read -r __ao_a < "${XDG_CONFIG_HOME:-$HOME/.config}/anodizedos/team-keuze"; } 2>/dev/null && [ "$__ao_a" = uit ] && { unset __ao_a; return 0; }
 set -- "$MODEL" "$KERNEN"
 [ -n "$1" ] || { [ -r /proc/device-tree/model ] && if [ -n "$BASH_VERSION" ]; then read -r __ao_a < /proc/device-tree/model; else __ao_a=$(tr -d '\0' < /proc/device-tree/model); fi; set -- "$__ao_a" "$2"; } 2>/dev/null
 [ -n "$2" ] || { read -r __ao_a < /sys/devices/system/cpu/present; set -- "$1" $((${__ao_a##*[-,]} + 1)); } 2>/dev/null
 case $1:$2 in
  PowerMac11,2:4) TV=quad TN="Quad bear" TZ="Four cores and a lot of steam.";;
  PowerMac11,2:*) TV=dualcore TN="Dual core cat" TZ="One chip, two blades.";;
  *:1) TV=single TN="Single core kitten" TZ="One sword, one very big helmet.";;
  *:2) TV=dualproc TN="Dual processor cats" TZ="Two chips, two brothers.";;
 esac
 __ao_k= __ao_l=; for __ao_a in "${PCI:-/sys/bus/pci/devices}"/*; do   # the graphics card that is in use (it has a driver); without any driver, as with safe graphics, the first card with a figure
  { read -r __ao_c < "$__ao_a/class" && read -r __ao_v < "$__ao_a/vendor" && read -r __ao_i < "$__ao_a/device"; } 2>/dev/null || continue
  case $__ao_c in 0x03*) __ao_l="$__ao_l ${__ao_v#0x}:${__ao_i#0x}"; [ -e "$__ao_a/driver" ] && { __ao_k=${__ao_v#0x}:${__ao_i#0x}; break; };; esac
 done
 for __ao_a in ${__ao_k:-$__ao_l}; do __ao_kaart "$__ao_a"; [ -z "$TK" ] || break; done
 unset __ao_a __ao_c __ao_v __ao_i __ao_k __ao_l
}
# PCI numbers: pci.ids. Every chip of a family gets the figure of that family, with its own name in front. Mobile versions are in the iMac G5.
__ao_kaart() {
 case $1 in
  10de:0321) set -- fx5200 "FX 5200 Ultra";; 10de:032[0-9a-f]) set -- fx5200 "FX 5200";;
  10de:0040) set -- 6800 "6800 Ultra";; 10de:0045|10de:0215|10de:00f9) set -- 6800 "6800 GT";; 10de:004[1-8]|10de:021[128]|10de:00f6) set -- 6800 "6800";;
  10de:0142|10de:00f4) set -- 6600 "6600 LE";; 10de:0140|10de:00f1) set -- 6600 "6600 GT";; 10de:014[1-9]|10de:00f2) set -- 6600 "6600";;
  10de:009d) set -- fx4500 "Quadro FX 4500";;
  10de:0092) set -- 7800 "7800 GT";; 10de:009[01]) set -- 7800 "7800 GTX";; 10de:009[3589]|10de:00f5) set -- 7800 "7800";;
  1002:415[0-57]|1002:4e5[0-6]) set -- 9600 "Radeon 9600";; 1002:3e5[04]|1002:5b62) set -- 9600 "Radeon X600";;
  1002:4e4[ab]) set -- 9800 "9800 XT";; 1002:4e4[89]) set -- 9800 "9800 Pro";; 1002:4e4[4-7]) set -- 9800 "9700";;
  1002:4a4f|1002:4b4[9bc]|1002:5d4[de]|1002:5d52) set -- x800 "X850";; 1002:4a4[89abcd]|1002:4a5[04]|1002:554[89abdef]|1002:5d4[89af]|1002:5d57) set -- x800 "X800";;
  1002:710[0-9ab]) set -- x1900 "X1800";; 1002:724[0378]|1002:7280) set -- x1900 "X1950";; 1002:724[4569abc]) set -- x1900 "X1900";;
  1002:68b8) set -- hd5770 "HD 5770";;   # out of a Mac Pro
  *) return;;
 esac
 TK=$1; case $1 in
  fx5200) TD="tortoise" TZ="$TZ Gets there in the end.";;
  6800) TD="frog" TZ="$TZ Two very big screens.";;
  6600) TD="tanuki" TZ="$TZ Cool, quiet, tea.";;
  7800) TD="crocodile" TZ="$TZ Fast, and knows it.";;
  fx4500) TD="beetle" TZ="$TZ The heavyweight.";;
  9600) TD="squirrel" TZ="$TZ The youngest of the family.";;
  9800) TD="rooster" TZ="$TZ Still the champion, ask him.";;
  x800) TD="fox" TZ="$TZ Quick and sly.";;
  x1900) TD="red panda" TZ="$TZ You will hear him coming.";;
  hd5770) TD="wolf" TZ="$TZ Changed masters, kept the sword.";;
 esac
 TM="$2 $TD"
}
case $0 in *team.sh) __ao_team; case $1 in vechter) echo "$TV";; kaart) echo "$TK";; namen) echo "$TN${TM:+ + $TM}";; kort) echo "$TN${TD:+ + $TD}";; regel) echo "$TZ";; *) printf '%s\n' "$TV" "$TK" "$TN" "$TM" "$TZ";; esac;; esac
