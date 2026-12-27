# sata.py [port]: read the SATA link registers of the G5 (Broadcom K2/Shasta) and try to bring the link up at 1.5 Gbit/s; touches the link only, never the disk contents
import mmap,ctypes,sys,time,glob
p=[d for d in glob.glob('/sys/bus/pci/devices/*/') if open(d+'vendor').read().strip()=='0x1166' and open(d+'class').read().startswith('0x01')][0]
res=[l.split() for l in open(p+'resource')]; b=[i for i,r in enumerate(res[:6]) if int(r[1],16)-int(r[0],16)+1==0x2000][0]
B=int(res[b][0],16); pg=mmap.PAGESIZE; f=open('/dev/mem','r+b'); m=mmap.mmap(f.fileno(),0x2000,offset=B//pg*pg); R=(ctypes.c_uint32*0x800).from_buffer(m,B%pg)
sw=lambda v:int.from_bytes(v.to_bytes(4,'big'),'little'); rd=lambda o:sw(R[o//4])
def wr(o,v): R[o//4]=sw(v); rd(o)
def st(n,t=''): print('port %d %-34s SStatus %03x SError %08x SControl %03x'%(n+1,t,rd(n*0x100+0x40),rd(n*0x100+0x44),rd(n*0x100+0x48)),flush=True)
print(p.split('/')[-2],'bar',b)
for n in range(4): st(n)
if len(sys.argv)>1:
    n=int(sys.argv[1])-1; o=n*0x100
    for name,spd in (('1.5 Gbit/s',1),('no limit',0)):
        wr(o+0x48,0x300|spd<<4|4); time.sleep(.1); wr(o+0x48,0x300|spd<<4|1); time.sleep(.05); wr(o+0x48,0x300|spd<<4)
        for i in range(4): time.sleep(.5); st(n,name+' after %.1f s'%((i+1)/2))
        wr(o+0x44,0xffffffff); st(n,'errors cleared')
