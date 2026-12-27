# lm64.py [set]: read the fan chip (LM63/LM64) on the X1900 through its I2C pads (line 0x92: mask 7e60, a 7e64, en 7e68, y 7e6c; clock bit 0, data bit 8)
import sys,time; sys.path.insert(0,'/tmp')
from g5regs import *
M,A,EN,Y=0x7e60,0x7e64,0x7e68,0x7e6c; C,D=1,0x100; W=lambda: time.sleep(0.00002)
def line(b,hi):  # open drain: enable = pull low
    v=rd(EN); wr(EN,(v&~b) if hi else (v|b)); W()
def get(b): return bool(rd(Y)&b)
def start(): line(D,1); line(C,1); line(D,0); line(C,0)
def stop(): line(D,0); line(C,1); line(D,1)
def put(x):
    for i in range(8): line(D,(x>>(7-i))&1); line(C,1); line(C,0)
    line(D,1); line(C,1); ack=not get(D); line(C,0); return ack
def getb(ack):
    v=0; line(D,1)
    for i in range(8): line(C,1); v=v<<1|get(D); line(C,0)
    line(D,0 if ack else 1); line(C,1); line(C,0); line(D,1); return v
def read(a,r):
    start(); ok=put(a<<1) and put(r); start(); ok=ok and put(a<<1|1); v=getb(False) if ok else None; stop(); return v
def write(a,r,v): start(); ok=put(a<<1) and put(r) and put(v); stop(); return ok
if __name__=='__main__':
    o=[rd(M),rd(A),rd(EN)]; print('pads before: mask %08x a %08x en %08x y %08x'%(*o,rd(Y)))
    wr(M,o[0]|C|D); wr(A,o[1]&~(C|D)); wr(EN,o[2]&~(C|D)); W(); print('idle lines: clock %d data %d'%(get(C),get(D)))
    found=[]
    for a in range(0x08,0x78):
        start(); k=put(a<<1); stop()
        if k: found.append(a)
    print('devices:',[hex(a) for a in found])
    for a in found:
        r={n:read(a,x) for n,x in dict(man=0xfe,chip=0xff,local=0,remote=1,remote_lsb=0x10,cfg1=3,cfg2=0xbf,fancfg=0x4a,pwm=0x4c,freq=0x4d,tach_l=0x46,tach_h=0x47,hyst=0x4f,crit=0x19,alert=2).items()}
        print(hex(a),r); print('   table temp/pwm:',[(read(a,0x50+2*i),read(a,0x51+2*i)) for i in range(8)])
    wr(EN,o[2]); wr(A,o[1]); wr(M,o[0])
