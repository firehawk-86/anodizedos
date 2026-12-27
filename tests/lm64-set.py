# find out how the fan reacts: polarity bit on (0x4a bit 4), then lower the duty in steps while watching speed and temperature
import sys,time; sys.path.insert(0,'/tmp')
from g5regs import *
import lm64 as L
o=[rd(L.M),rd(L.A),rd(L.EN)]; wr(L.M,o[0]|0x101); wr(L.A,o[1]&~0x101); wr(L.EN,o[2]&~0x101); a=0x18
def st(t):
    l=L.read(a,0x46); h=L.read(a,0x47); c=((h or 0)<<8)|((l or 0)&0xfc)
    print('%-22s cfg %02x pwm %2s  %5d rpm  chip %5.1f C  board %s C'%(t,L.read(a,0x4a),L.read(a,0x4c),5400000//c if c and c<0xfffc else 0,L.read(a,1)+16+L.read(a,0x10)/256,L.read(a,0)),flush=True)
assert L.read(a,0xff)==0x51; f=L.read(a,0x4d); top=2*f; st('as found, max %d'%top)
L.write(a,0x4a,0x20); L.write(a,0x4c,0); 
for pct in (75,50,35):   # wiring is inverted: a higher value is slower as long as the polarity bit is off
    L.write(a,0x4c,round(top*(100-pct)/100)); time.sleep(5); st('target %d%%'%pct)
wr(L.EN,o[2]); wr(L.A,o[1]); wr(L.M,o[0])
