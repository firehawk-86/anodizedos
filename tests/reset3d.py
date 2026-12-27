# reset3d.py: soft-reset the whole 3D part (VAP, RE, PP, RB, GA), more than the kernel does (VAP and GA)
import sys,time; sys.path.insert(0,'/tmp')
from g5regs import *
print('before RBBM %08x'%rd(0xe40))
wr(0x740,0); time.sleep(.01)
for name,m in (('GA+VAP',1<<2|1<<13),('GA+VAP+RE+PP+RB',1<<2|1<<3|1<<4|1<<6|1<<13),('all but HI, MC, HDP, DISP',0x2000|0x7d)):
    wr(0xf0,m); time.sleep(.05); a=rd(0xf0); wr(0xf0,0); time.sleep(.02); s=rd(0xe40); print('%-28s set %08x RBBM %08x'%(name,a,s))
    if not s>>31: break
