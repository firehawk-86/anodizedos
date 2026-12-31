set -e; apt-get -qq update >/dev/null 2>&1; apt-get -qq install -y --no-install-recommends genisoimage udftools >/dev/null 2>&1
cd /t; mkdir -p /b/Map; echo hallo > /b/leesmij.txt; head -c 3000000 /dev/urandom > /b/Map/groot.bin
xorriso -as mkisofs -quiet -J -R -V ISOSCHIJF -o iso.iso /b
xorriso -as mkisofs -quiet -J -R -hfsplus -V HYBRIDE -o hybride.iso /b 2>&1 | tail -2
genisoimage -quiet -hfs -part -hfs-volid OUDMAC -V OUDMAC -J -R -o oudmac.iso /b 2>&1 | tail -2
truncate -s 60M udf.iso; mkudffs --media-type=dvd -b 2048 -l UDFSCHIJF udf.iso >/dev/null
xorriso -as mkisofs -quiet -J -R -hfsplus -V MACSPEL -o /bron.iso /b 2>&1 | tail -2
python3 - <<'P'
import struct
b=open("/bron.iso","rb").read(); bs0=struct.unpack(">H",b[2:4])[0]; h=None
for i in range(1,20):   # the Mac part of a hybrid disc is a whole Mac volume: take only that
    for q in (512,2048):
        e=b[i*q:i*q+136]
        if e[:2]==b"PM" and e[48:80].rstrip(b"\0")==b"Apple_HFS" and h is None:
            s0,c=struct.unpack(">II",e[8:16]); print("Mac part at",s0,c,"block",bs0,"entries",q); h=b[s0*bs0:(s0+c)*bs0]
assert h[1024:1026] in (b"H+",b"HX"), h[1024:1026]; open("/h.img","wb").write(h.ljust(-(-len(h)//2048)*2048,b"\0"))
h=open("/h.img","rb").read()
def apm(bs, naam):
    st=64*2048//bs; n=len(h)//bs; tot=st+n
    d=bytearray(b"ER"+struct.pack(">HI",bs,tot)).ljust(bs,b"\0")
    def e(start,cnt,nm,ty): return struct.pack(">HHIII32s32sIII",0x504D,0,2,start,cnt,nm,ty,0,cnt,0x33).ljust(bs,b"\0")
    b=bytes(d)+e(1,63,b"Apple",b"Apple_partition_map")+e(st,n,b"MACSPEL",b"Apple_HFS")
    open(naam,"wb").write(b.ljust(st*bs,b"\0")+h)
apm(512,"mac512.iso"); apm(2048,"mac2048.iso")
P
cp /h.img kaal.iso; ls -la; for f in *.iso; do echo "$f: $(blkid -p -o export $f | grep -E '^(TYPE|PTTYPE|LABEL)' | xargs)"; done
