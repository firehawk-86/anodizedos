#!/bin/bash
# cross build against the headers and libraries of the PowerOS base
set -e
D=/tmp/dev; mkdir -p $D; for p in libxcb1-dev libxcb-shm0-dev libx11-dev x11proto-dev libxcb1 libxcb-shm0 libx11-6; do F=$(awk -v RS= "/^Package: $p\n/" /work/build/Packages-sid | sed -n 's/^Filename: //p' | head -1); curl -sfL http://ftp.ports.debian.org/debian-ports/$F -o /tmp/d.deb; dpkg-deb -x /tmp/d.deb $D; done
mkdir -p /work/overlay/usr/lib/poweros
powerpc64-linux-gnu-gcc -shared -fPIC -O3 -mcpu=970 -maltivec -Wall -Wextra -I$D/usr/include /work/src/ffkleur/ffkleur.c -o /work/overlay/usr/lib/poweros/ffkleur.so -ldl -lpthread
powerpc64-linux-gnu-strip /work/overlay/usr/lib/poweros/ffkleur.so; powerpc64-linux-gnu-objdump -d /work/overlay/usr/lib/poweros/ffkleur.so | grep -cE 'vperm|stvx'; ls -la /work/overlay/usr/lib/poweros/
dpkg-deb -x $(ls /work/build/aptcache/firefox_*.deb | head -1) /tmp/fx; ls -la /tmp/fx/usr/bin; head -c 300 /tmp/fx/usr/bin/firefox | strings | head -5; grep -h ^Exec= /tmp/fx/usr/share/applications/*.desktop
