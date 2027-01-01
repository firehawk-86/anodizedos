#!/bin/bash
# team-kaart.sh [OLD_TEAM.SH]: which figure of the team belongs to the graphics card, for made-up Macs (runs on the PC, about 2 s; needs dash: podman run --rm --network none -v "$PWD:/w:ro" -w /w localhost/poweros-build bash tests/team-kaart.sh). With an older team.sh: also shows every Mac where the answer changed
command -v dash > /dev/null || { echo "dash is missing, see the first lines"; exit 2; }; cd "$(dirname "$0")/.."; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p $T/share/team; S=overlay/usr/share/anodizedos/team.sh; F=0
mac() { rm -rf $T/pci; mkdir -p $T/pci; local n=0 k v; for k in $1; do n=$((n+1)); v=$T/pci/000$n:00:00.0; mkdir $v; echo 0x030000 > $v/class; echo "0x${k%%:*}" > $v/vendor; k=${k#*:}; echo "0x${k%%=*}" > $v/device; case $k in *=*) ln -s ../../${k#*=} $v/driver; mkdir -p $T/${k#*=};; esac; done; }
vraag() { MODEL=PowerMac11,2 KERNEN=2 PCI=$T/pci TEAM=$T/share XDG_CONFIG_HOME=$T/geen $1 $2 alles | sed -n '2p;4p' | paste -sd' '; }
t() { mac "$1"; for sh in dash bash; do a=$(vraag $sh $S); [ "$a" = "$2" ] || { F=1; echo "WRONG ($sh) $1: '$a' and not '$2'"; }; done; [ -z "$O" ] || { b=$(vraag dash $O); [ "$b" = "$a" ] || echo "changed: $1: was '$b', now '$a'"; }; }
O=$1
t "10de:0142=nouveau" "6600 6600 LE tanuki"; t "10de:0142" "6600 6600 LE tanuki"; t "1002:7240=radeon" "x1900 X1950 red panda"; t "10de:009d=nouveau 10de:0140=nouveau" "fx4500 Quadro FX 4500 beetle"; t "10de:0142 1002:7240=radeon" "x1900 X1950 red panda"; t "1002:7240=radeon 10de:0142" "x1900 X1950 red panda"
t "1002:ffff 10de:0142" "6600 6600 LE tanuki"; t "10de:0142 1002:ffff=radeon" " "; t "10de:0142 1002:68b8=radeon" "hd5770 HD 5770 wolf"; t "1002:68b8" "hd5770 HD 5770 wolf"; t "" " "
[ $F = 0 ] && echo "ALL GOOD"; exit $F
