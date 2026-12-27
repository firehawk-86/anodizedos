# g5regs.py: look at / test the R5xx byte-swap registers on the real G5 (run as root there). Off-screen memory only.
import mmap,ctypes,sys,struct
D='/sys/bus/pci/devices/0000:0a:00.0/'
def mp(n,l):
    f=open(D+n,'r+b'); m=mmap.mmap(f.fileno(),l); return m
rm=mp('resource2',0x10000); fm=mp('resource0',0x4000000)
R=(ctypes.c_uint32*(0x10000//4)).from_buffer(rm); F=(ctypes.c_uint32*(0x4000000//4)).from_buffer(fm)
sw=lambda v: struct.unpack('<I',struct.pack('>I',v&0xffffffff))[0]
rd=lambda r: sw(R[r//4])
def wr(r,v): R[r//4]=sw(v); rd(r)
def vram(off): wr(0,off|0x80000000); return rd(4)
O=0x2000000
def test(name):
    old=F[O//4]; F[O//4]=0x11223344; F[O//4]; rd(0xb00); rd(0xb00)
    print('%-34s cntl=%08x host-path=%08x  written 11223344, in vram %08x, read back %08x'%(name,rd(0xb00),rd(0x130),vram(O),F[O//4]))
if __name__=='__main__':
    for r in (0xb00,0xb04,0xb08,0xb0c,0x130,0x134,0x2c04,0x6104,0x610c,0x6110,0x6120,0x6480,0x64c0): print('%04x = %08x'%(r,rd(r)))
    s=rd(0xb00); test('as found')
    for v,n in ((0,'no swap'),(1<<21,'AP0 32'),(5<<21,'AP0+AP1 32'),(5<<20,'AP0+AP1 16')): wr(0xb00,v); test(n)
    wr(0xb00,0)
    # surface register 7 around the test address
    b=0xb04+7*16; o=[rd(b),rd(b+4),rd(b+8)]
    wr(b+8,(1<<21)|(1<<23)); wr(b,O); wr(b+4,O+0xffff); test('surface 7, AP0+AP1 32')
    wr(b+8,o[2]); wr(b,o[0]); wr(b+4,o[1]); wr(0xb00,s); test('restored')
