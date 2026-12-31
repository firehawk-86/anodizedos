# spelschijf.sh (in the build container, tests/run/dvd on /t): a disc made for the Mac alone with a make-believe Doom 3 on it (random bytes under the names of the real files), to see whether our Doom 3 program takes it over from the disc
set -e; mkdir -p "/b/Doom 3/base" "/b/Doom 3/Doom 3.app/Contents"; for i in 0 1 2 3 4 5 6 7 8; do head -c $((400000+i*1000)) /dev/urandom > "/b/Doom 3/base/pak00$i.pk4"; done; echo x > "/b/Doom 3/Doom 3.app/Contents/Info.plist"
(cd "/b/Doom 3/base"; sha256sum pak*) > /t/doom.sum; xorriso -as mkisofs -quiet -J -R -hfsplus -V "Doom 3" -o /bron.iso /b 2>&1 | grep -v "^xorriso\|^$" || true
python3 - <<'P'
import struct
b=open("/bron.iso","rb").read(); q=struct.unpack(">H",b[2:4])[0]; h=None
for i in range(1,20):
    e=b[i*512:i*512+136]
    if e[:2]==b"PM" and e[48:80].rstrip(b"\0")==b"Apple_HFS": s,c=struct.unpack(">II",e[8:16]); h=b[s*q:(s+c)*q]; break
h=h.ljust(-(-len(h)//2048)*2048,b"\0"); n=len(h)//512; e=lambda s,c,ty: struct.pack(">HHIII32s32sIII",0x504D,0,2,s,c,b"x",ty,0,c,0x33).ljust(512,b"\0")
open("/t/doom.iso","wb").write((b"ER"+struct.pack(">HI",512,256+n)).ljust(512,b"\0")+e(1,63,b"Apple_partition_map")+e(256,n,b"Apple_HFS")+bytes(131072-1536)+h)
P
ls -la /t/doom.iso /t/doom.sum
