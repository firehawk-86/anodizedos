# lijsten-crc.py DIR...: check the checksum at the end of every list file (.vlpset); Firefox throws a file away at the start when it is wrong
import sys,struct,glob,os
T=[]
for i in range(256):
    c=i
    for _ in range(8): c=(c>>1)^0x82F63B78 if c&1 else c>>1
    T.append(c)
bad=0
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d+'/**/*.vlpset',recursive=True)):
        b=open(f,'rb').read(); c=0xffffffff
        for x in b[:-4]: c=T[(c^x)&255]^(c>>8)
        s=struct.unpack('>I',b[-4:])[0]
        bad+=c!=s; c!=s and print('BAD', f)
print('checksums:', 'all right' if not bad else str(bad)+' wrong'); sys.exit(bad>0)
