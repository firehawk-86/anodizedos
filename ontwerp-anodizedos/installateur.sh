#!/bin/bash
# installateur.sh RENDERS: the plates of the installer (O=RENDERS ontwerp-anodizedos/ruimte/proef.sh "plaat-light plaatblue-light ..." 616 24) into the overlay, 308 x 560
cd "$(dirname "$0")/.."; I=overlay/usr/share/anodizedos/installateur; mkdir -p $I
for m in light:licht dark:donker; do for k in :uit blue:blauw gold:goud copper:koper green:groen red:rood; do magick "$1/plaat${k%:*}-${m%:*}.png" -filter Lanczos -resize 308x560 -depth 8 -strip -sampling-factor 4:4:4 -quality 88 $I/${k#*:}-${m#*:}.jpg; done; done; du -sh $I
