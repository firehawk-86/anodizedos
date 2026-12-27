# send register writes to each quad pipe separately and see whether the 3D engine becomes idle again; a pipe that does not answer leaves GA busy
import sys,time,os; sys.path.insert(0,'/tmp')
from g5regs import *
def st(t): print('%-46s RBBM %08x'%(t,rd(0xe40)),flush=True)
st('start'); print('SU_REG_DEST %08x GB_PIPE_SELECT %08x'%(rd(0x42c8),rd(0x402c)))
for n in range(4):
    wr(0x42c8,1<<n); st('pipe %d chosen'%n)
    for r,v in ((0x4300,0x00040080|n),(0x4304,n),(0x4600,n),(0x4e00,0x100|n)):
        wr(r,v); time.sleep(.02); s=rd(0xe40); print('  wrote %04x=%08x read %08x RBBM %08x%s'%(r,v,rd(r),s,'  STUCK' if s>>31 else ''),flush=True)
        if s>>31: break
wr(0x42c8,15); st('all pipes')
