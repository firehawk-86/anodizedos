#!/bin/bash
# Firefox colour check, both drawing paths at once; compares real pixel values
R=/tmp/r; mkdir $R; tar xf /work/build/rootfs-base.tar --exclude='./dev/*' -C $R; for m in proc sys dev; do mount --rbind /$m $R/$m; done; mount -t tmpfs t $R/dev/shm 2>/dev/null
cp -a /work/overlay/usr/lib/poweros $R/usr/lib/; cp -a /work/overlay/usr/local/bin/firefox $R/usr/local/bin/; cp -a /work/overlay/etc/firefox $R/etc/; mkdir -p $R/usr/lib/firefox/distribution; cp $R/etc/firefox/policies/policies.json $R/usr/lib/firefox/distribution/
D=$(basename $(ls $R/usr/share/applications/firefox*.desktop)); sed 's|^Exec=/usr/lib/firefox/firefox|Exec=/usr/local/bin/firefox|' $R/usr/share/applications/$D > /work/overlay/usr/local/share/applications/$D; echo "desktop: $D"
(apt-get update -qq; apt-get install -y -qq --no-install-recommends xvfb x11-apps) >/dev/null 2>&1
magick -size 60x60 gradient:'#ff0000-#ffff00' $R/tmp/p.png; magick -size 60x60 xc:'#20c040' $R/tmp/p.jpg
cat > $R/tmp/t.html <<'H'
<html><body style="margin:0;background:#fff;font:24px sans-serif"><div style="display:flex;height:100px"><div style="flex:1;background:#f00">rood</div><div style="flex:1;background:#0f0">groen</div><div style="flex:1;background:#00f;color:#fff">blauw</div><div style="flex:1;background:#ff0">geel</div></div>
<div style="height:60px;background:linear-gradient(90deg,#f80,#08f)">verloop oranje naar blauw</div><canvas id=c width=300 height=80></canvas><svg width=100 height=80><rect width=100 height=80 fill="#0a7aff"/></svg><img src=p.png width=80 height=80><img src=p.jpg width=80 height=80><p id=j>JavaScript werkt niet</p>
<script>document.getElementById('j').textContent='JavaScript werkt';const c=document.getElementById('c').getContext('2d');c.fillStyle='#f0f';c.fillRect(0,0,150,80);c.fillStyle='#0ff';c.fillRect(150,0,150,80)</script></body></html>
H
export QEMU_CPU=power7 HOME=/root LC_ALL=C.UTF-8 MOZ_DISABLE_CONTENT_SANDBOX=1
run() { n=$1; d=$2; shift 2; Xvfb :$d -screen 0 1000x600x24 -nolisten tcp "$@" >/dev/null 2>&1 & sleep 1; mkdir -p $R/tmp/pf$n
 DISPLAY=:$d timeout 90 chroot $R /usr/local/bin/firefox --no-remote --profile /tmp/pf$n --width 1000 --height 600 file:///tmp/t.html >/tmp/$n.log 2>&1 &
 for i in $(seq 1 26); do sleep 3; xwd -root -display :$d -silent 2>/dev/null | convert xwd:- /tmp/$n.png 2>/dev/null; [ "$(convert /tmp/$n.png -format '%[pixel:p{600,150}]' info: 2>/dev/null)" != "$(convert /tmp/$n.png -format '%[pixel:p{950,560}]' info: 2>/dev/null)" ] && { sleep 5; xwd -root -display :$d -silent | convert xwd:- /tmp/$n.png; break; }; done
 cp /tmp/$n.png /work/tests/ff-$n.png; echo "== $n after $((i*3)) s"; for p in rood:125,160 groen:375,160 blauw:625,160 geel:875,160; do echo "  ${p%%:*} $(convert /tmp/$n.png -format "%[hex:u.p{${p#*:}}]" info:)"; done; grep -iE 'ld.so|preload|undefined|crash' /tmp/$n.log | head -3; }
run shm 7 > /tmp/o1 & run noshm 8 -extension MIT-SHM > /tmp/o2 & wait %1 %2 2>/dev/null; sleep 0; wait; cat /tmp/o1 /tmp/o2
