#!/bin/bash
# which conversion step turns the colours? no X server involved
R=/tmp/r; mkdir $R; tar xf /work/build/rootfs-base.tar --exclude='./dev/*' --exclude='./usr/lib/libreoffice' --exclude='./usr/lib/firefox' --exclude='./usr/share/doc' -C $R; mount --rbind /proc $R/proc; mount --rbind /dev $R/dev; cp /work/tests/balken.mp4 $R/tmp/; export LC_ALL=C.UTF-8 HOME=/root
p() { python3 -I -c "
import sys; d=open(sys.argv[1],'rb').read(); w=854; y=300; n=4
print(sys.argv[2].ljust(34), ' '.join(d[(y*w+x)*n:(y*w+x)*n+4].hex() for x in (120,320,540,740)))" $1 "$2" 2>&1 | tail -1; }
for cpu in power7 970fx; do for f in argb 0rgb rgb0 bgr0 bgra; do (QEMU_CPU=$cpu timeout 50 chroot $R ffmpeg -loglevel error -y -ss 1 -i /tmp/balken.mp4 -frames:v 1 -pix_fmt $f -f rawvideo /tmp/$cpu-$f.raw 2>&1 | head -2; p $R/tmp/$cpu-$f.raw "ffmpeg $f ($cpu)") & done; done; wait
(QEMU_CPU=power7 timeout 50 chroot $R ffmpeg -loglevel error -y -cpuflags 0 -ss 1 -i /tmp/balken.mp4 -frames:v 1 -pix_fmt argb -f rawvideo /tmp/c0.raw; p $R/tmp/c0.raw "ffmpeg argb zonder altivec") &
for z in yes no; do (mkdir -p $R/tmp/m$z; QEMU_CPU=power7 timeout 50 chroot $R mpv --no-config --really-quiet --ao=null --start=1 --frames=1 --vo=image --vo-image-format=png --vo-image-outdir=/tmp/m$z --sws-allow-zimg=$z /tmp/balken.mp4; f=$(ls $R/tmp/m$z/*.png | head -1); echo "mpv image zimg=$z  $(convert $f -format '%[hex:u.p{120,300}] %[hex:u.p{320,300}] %[hex:u.p{540,300}] %[hex:u.p{740,300}]' info:)") & done; wait
