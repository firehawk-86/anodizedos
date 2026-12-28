#!/bin/bash
# startfilm.sh VM SECONDS NAME: film the start of a test Mac (container VM, e.g. pwr-26): a picture every half second, only the changes are kept.
# -> tests/run/film-NAME.png (the changes with their time) and a line per change with its brightness. Shows whether the boot picture stays or goes away for a moment.
cd ~/Work/poweros; exec podman exec -e MON=mon-$1 $1 bash -c 'cd /work/tests/run; S=$1; N=$2; rm -rf /tmp/film; mkdir /tmp/film; b=$(date +%s%N); v=; n=0
while t=$(( ($(date +%s%N)-b)/100000000 )); [ $t -lt $((S*10)) ]; do echo "screendump /work/tests/run/film-$N.ppm" | socat -t.3 - unix-connect:/work/tests/run/$MON >/dev/null 2>&1; [ -s film-$N.ppm ] || { sleep .4; continue; }
h=$(md5sum < film-$N.ppm); if [ "$h" != "$v" ]; then v=$h; f=$(printf "/tmp/film/%05d.jpg" $t); convert film-$N.ppm -resize 320x200! -gravity south -background black -fill white -pointsize 14 -splice 0x18 -annotate +0+1 "$((t/10)).$((t%10)) s" $f 2>/dev/null; echo "$((t/10)).$((t%10)) s  brightness $(convert film-$N.ppm -colorspace gray -format "%[fx:round(mean*1000)/10]" info: 2>/dev/null) %"; fi; sleep .15; done
rm -f film-$N.ppm; montage $(ls /tmp/film/*.jpg | tail -${3:-40}) -tile 6x -geometry +3+3 -background "#333" film-$N.png; ls -la film-$N.png' film "$2" "$3" "$4"
