#!/bin/bash
# does Firefox draw a page with the right colours on big-endian?
R=/tmp/r; mkdir $R; tar xf /work/build/rootfs-base.tar --exclude='./dev/*' -C $R; for m in proc sys dev; do mount --rbind /$m $R/$m; done
(apt-get update -qq; apt-get install -y -qq --no-install-recommends xvfb x11-apps) >/dev/null 2>&1
cat > $R/tmp/t.html <<'H'
<html><body style="margin:0;background:#fff;font:28px sans-serif"><div style="display:flex;height:120px"><div style="flex:1;background:#f00">rood</div><div style="flex:1;background:#0f0">groen</div><div style="flex:1;background:#00f;color:#fff">blauw</div><div style="flex:1;background:#ff0">geel</div></div>
<div style="height:100px;background:linear-gradient(90deg,#f80,#08f)">verloop oranje naar blauw</div><p id=j>JavaScript werkt niet</p><canvas id=c width=300 height=80></canvas><svg width=200 height=80><circle cx=40 cy=40 r=36 fill="#0a7aff"/></svg>
<script>const f=async()=>{const s=[...Array(5)].map((_,i)=>i**2).join();document.getElementById('j').textContent=`JS ok: ${s} ${/(?<y>\d{4})/.exec('2026').groups.y} ${navigator.userAgent}`;const c=document.getElementById('c').getContext('2d');c.fillStyle='#f0f';c.fillRect(0,0,150,80);c.fillStyle='#0ff';c.fillRect(150,0,150,80)};f()</script></body></html>
H
Xvfb :7 -screen 0 1000x640x24 -nolisten tcp & sleep 1; export QEMU_CPU=power7 HOME=/root DISPLAY=:7 LC_ALL=C.UTF-8 MOZ_DISABLE_CONTENT_SANDBOX=1 MOZ_WEBRENDER=1
s=$SECONDS; timeout 95 chroot $R firefox --no-remote --width 1000 --height 640 file:///tmp/t.html >/tmp/ff.log 2>&1 & for i in 45 40; do sleep $i; xwd -root -display :7 -silent | convert xwd:- /work/tests/ff.png; done; tail -5 /tmp/ff.log | cut -c1-200
