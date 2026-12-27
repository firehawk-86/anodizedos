# g5-pijp.py N: let the 3D engine use N of its pipelines (before the first draw, GPU idle)
import sys; sys.path.insert(0,'/tmp')
from g5regs import *
n=int(sys.argv[1]); t={1:0,2:3,3:6,4:7}[n]; assert not rd(0xe40)>>31
wr(0x42c8,(1<<n)-1); wr(0x4018,0x11|t<<1); print('pipes %d: GB_TILE_CONFIG %08x RBBM %08x'%(n,rd(0x4018),rd(0xe40)))
