# g5teken.py RAWFILE SWAP: put a 1920x1200 big-endian XRGB picture on head 0 and set the display engine's byte swap (0x610c)
import sys; sys.path.insert(0,'/tmp')
from g5regs import *
s=int(sys.argv[2]); print('0x610c was %08x'%rd(0x610c)); wr(0x610c,s); print('0x610c now %08x'%rd(0x610c))
d=open(sys.argv[1],'rb').read(); b=0x8000; p=1920*4
for y in range(1200): ctypes.memmove(ctypes.addressof(F)+b+y*p,d[y*p:(y+1)*p],p)
print('first pixel in vram %08x'%vram(b)); print('enable=%x control=%08x pitch=%d surf=%08x'%(rd(0x6100),rd(0x6104),rd(0x6120),rd(0x6110)))
