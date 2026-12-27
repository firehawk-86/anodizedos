# read the pipe configuration of the Radeon X1900
import sys; sys.path.insert(0,'/tmp')
from g5regs import *
def pll(i): wr(0x8,i&0x3f); return rd(0xc)
v=rd(0x402c); print('GB_PIPE_SELECT   %08x  ids %s  mask %s  max-pipe field %d -> driver counts %d pipes; bits 14-31: %x'%(v,[(v>>(2*i))&3 for i in range(4)],format(v>>8&15,'04b'),v>>12&3,(v>>12&3)+1,v>>14))
for n,r in (('DST_PIPE_CONFIG',0x170c),('GB_TILE_CONFIG',0x4018),('SU_REG_DEST',0x42c8),('GB_FIFO_SIZE',0x4024),('GB_FIFO_SIZE2',0x4128),('GB_PIPE_SELECT2',0x4124),('GA_ENHANCE',0x4274),('GB_ENABLE',0x4008),('GB_SELECT',0x401c),('RBBM_STATUS',0xe40),('CONFIG_MEMSIZE',0xf8),('VAP_CNTL',0x2080),('VAP_CNTL_STATUS',0x2140)): print('%-16s %08x'%(n,rd(r)))
print('PLL 0x0d         %08x'%pll(0xd)); print('PLL', ' '.join('%02x:%08x'%(i,pll(i)) for i in range(0x40)))
