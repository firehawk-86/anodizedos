#!/bin/bash
# inside the container: look at the boot partition of the installed test disk
cd /tmp; qemu-img convert -O raw /work/tests/run/doel.qcow2 d.raw; python3 - <<'P'
import struct
f=open('/tmp/d.raw','rb'); f.seek(512); n=struct.unpack('>I',f.read(512)[4:8])[0]
for i in range(n):
    f.seek(512*(i+1)); b=f.read(512); s,c=struct.unpack('>II',b[8:16]); print(i+1,s,c,b[16:48].rstrip(b'\0').decode(),b[48:80].rstrip(b'\0').decode(),hex(struct.unpack('>I',b[88:92])[0]))
    if i==1:
        f.seek(s*512+1024); h=f.read(512); print('  vol sig',h[:2],'finderinfo',[hex(x) for x in struct.unpack('>8I',h[80:112])]); f.seek(s*512); open('/tmp/b.img','wb').write(f.read(c*512))
P
7z l b.img 2>/dev/null | tail -25; file b.img
