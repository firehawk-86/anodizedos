#!/bin/bash
# zet.sh: the test box for an update with a restart. It runs on this PC, with everything in build/ronde.
# NAS=1 before a command: on the NAS instead (ssh name "nas"), in the Docker volume anodizedos-proef (on the SSD, left out of the nightly copies to the backup machines).
#   zet.sh doos            build the box (NAS=1: and load it there)
#   zet.sh schijf N [FILE] bring tests/run/doelN.qcow2 (or tests/run/FILE), the disk with version N as installed
#   zet.sh bron N          bring build/uitgave/bronN, the signed package source of version N
#   zet.sh draai FROM TO   start the update test; refuses while one is running (NAS=1: goes on when this PC is off)
#   zet.sh start N         only start the disk of version N and judge it (at most two at the same time: 3 GB of memory each)
#   zet.sh los N FOLDER    lay the files in FOLDER (a tree from / on) over version N, then "start Nlos"; CPUS=0.7 before start or draai: a slower machine
#   zet.sh uitslag [all]   the newest report, or the first line of every report
#   zet.sh foto            fetch the pictures of the newest report to tests/run/nas-voor.png and nas-na.png
set -e -o pipefail; cd "$(dirname "$0")/../.."; I=localhost/anodizedos-proef
if [ "$NAS" = 1 ]; then V=anodizedos-proef; n() { ssh -o ConnectTimeout=10 nas "sudo -n docker $1"; }
else V=$PWD/build/ronde; mkdir -p $V; n() { bash -c "nice -n 10 podman $1"; }; fi; M="-v $V:/work/tests/run"
# breng FOLDER: tar from stdin into the volume, no network
breng() { n "run --rm -i --network none $M --entrypoint sh $I -c 'mkdir -p /work/tests/run/$1 && tar x --no-same-owner -C /work/tests/run/$1'"; }
som() { n "run --rm --network none $M --entrypoint sh $I -c 'cd /work/tests/run/$1 && $2'"; }
case $1 in
doos) o=$(n "images -q $I"); podman build -q -t $I -f tests/nas/Containerfile . ; [ "$NAS" = 1 ] || exit 0; podman save --format docker-archive $I | gzip -1 | n "load"; n "volume create $V"; [ -z "$o" ] || [ "$o" = "$(n "images -q $I")" ] || n "rmi $o" || true ;;   # the box before this one goes, unless a test still runs in it
schijf) f=doel${2:?version}.qcow2; [ -s tests/run/${3:-$f} ]; tar c -C tests/run --transform "s/.*/$f/" ${3:-$f} | breng basis; a=$(sha256sum < tests/run/${3:-$f}); b=$(som basis "chmod 444 $f; sha256sum < $f"); [ "$a" = "$b" ] && echo "$f is there, checksum equal" || { echo "$f DIFFERS"; exit 1; } ;;
bron) d=bron${2:?version}; [ -s build/uitgave/$d/Packages ]; n "run --rm --network none $M --entrypoint rm $I -rf /work/tests/run/bron/$d"; tar c -C build/uitgave $d | breng bron; a=$(cd build/uitgave/$d; sha256sum * | LC_ALL=C sort | sha256sum); b=$(som bron/$d "sha256sum * | LC_ALL=C sort | sha256sum"); [ "$a" = "$b" ] && echo "$d is there, checksums equal" || { echo "$d DIFFERS"; exit 1; } ;;
draai) n "run -d --rm --name anodizedos-proef ${BEWAAR:+-e BEWAAR=1} --cpus ${CPUS:-3} --cpu-shares 256 --memory 5g --pids-limit 512 --cap-drop ALL --security-opt no-new-privileges -e TZ=CET-1CEST,M3.5.0,M10.5.0/3 $M $I ${2:?from} ${3:?to}" ;;
start) n "run -d --rm --name anodizedos-start-$2-$(date +%M%S%N | cut -c1-7) --cpus ${CPUS:-3} --cpu-shares 256 --memory 5g --pids-limit 512 --cap-drop ALL --security-opt no-new-privileges -e TZ=CET-1CEST,M3.5.0,M10.5.0/3 $M $I start ${2:?version}" ;;
los) d=${3:?folder}; n "run --rm --network none $M --entrypoint rm $I -rf /work/tests/run/los"; tar c -C "$d" . | breng los; n "run -d --rm --name anodizedos-los --cpus 3 --cpu-shares 256 --memory 5g --pids-limit 512 --cap-drop ALL --security-opt no-new-privileges -e TZ=CET-1CEST,M3.5.0,M10.5.0/3 $M $I los ${2:?version}" ;;
uitslag) if [ "$2" = all ]; then som verslag 'for d in *; do echo "$d: $(head -1 $d/uitslag.txt 2>/dev/null || echo no result)"; done'; else som verslag 'd=$(ls | tail -1); echo "== $d"; cat $d/log.txt'; fi ;;
foto) for p in voor na; do som verslag "cat \$(ls -d */$p.png | tail -1)" > tests/run/nas-$p.png; done; ls -l tests/run/nas-{voor,na}.png ;;
*) sed -n 2,11p "$0"; exit 1 ;;
esac
