# dump3d.py: read all registers of the 3D part (and the general blocks) of the card, print the non-zero ones
import sys; sys.path.insert(0,'/tmp'); from g5regs import *
skip=set(range(0x2000,0x2080,4))|{0x2084,0x2208,0x4250,0x4254}
# only on a fresh, idle card: on a hung one the reads never return and take the whole Mac down (happened 2026-12-23); everything from 0x2080 to 0x23ff left out: reading there froze a FRESH card and the whole Mac too (2026-12-23 19:35, the first impossible answers were 4ff8 and 4ffc=ffffffff, so 0x4f00-0x4fff is left out as well; full result in g5info/3d/dump-1935.txt, no need to run this again)
if rd(0xe40)>>31: sys.exit('card busy or gone, not reading')
for a,b in ((0x4000,0x4400),(0x4600,0x4700),(0x4b00,0x4c00),(0x4e00,0x4f00)):
    for r in range(a,b,4):
        if r in skip: continue
        v=rd(r)
        if v: print('%04x %08x'%(r,v),flush=True)
