# klokken.py [on]: clock gating of the R5xx blocks. bit0 force on, bit1 max latency, bit2 clock running (status), bit3 programmable shut-off
import sys,time; sys.path.insert(0,'/tmp')
from g5regs import *
def pll(i): wr(0x8,i&0x3f); return rd(0xc)
def pllw(i,v): wr(0x8,(i&0x3f)|0x80); wr(0xc,v); wr(0x8,0)
L=[0xf,0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x26,0x27,0x28]
def show(t): print(t,'RBBM %08x'%rd(0xe40),' '.join('%02x:%s%s'%(i,'F' if pll(i)&1 else '-','on' if pll(i)&4 else 'OFF') for i in L))
show('before')
if 'on' in sys.argv:
    for i in L:
        v=pll(i)
        if not v&1: pllw(i,v|1)
    time.sleep(.05); show('forced')
    time.sleep(.3); print('RBBM %08x'%rd(0xe40))
