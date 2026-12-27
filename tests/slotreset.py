# slotreset.py: reset the graphics slot through its bridge (like power-on for the card) and put the PCI settings back; only when no driver uses the card
import time,struct,sys
G='/sys/bus/pci/devices/0000:0a:00.0/config'; B='/sys/bus/pci/devices/0000:00:0b.0/config'
def rdc(f,o,n): 
    with open(f,'rb') as h: h.seek(o); return h.read(n)
def wrc(f,o,b):
    with open(f,'r+b',buffering=0) as h: h.seek(o); h.write(b)
save=rdc(G,0,256); print('card %s cmd %s bars %s'%(save[:4].hex(),save[4:6].hex(),save[16:40].hex()))
bc=struct.unpack('<H',rdc(B,0x3e,2))[0]; print('bridge control %04x'%bc)
wrc(B,0x3e,struct.pack('<H',bc|0x40)); time.sleep(.1); wrc(B,0x3e,struct.pack('<H',bc)); 
for i in range(40):
    time.sleep(.1); v=rdc(G,0,4)
    if v==save[:4]: break
print('back after %.1f s: %s cmd %s bar0 %s'%((i+1)/10,v.hex(),rdc(G,4,2).hex(),rdc(G,16,4).hex()))
for o in list(range(0x10,0x40,4))+[0xc]: wrc(G,o,save[o:o+4])
for o in range(0x40,0x100,4):
    if rdc(G,o,4)!=save[o:o+4]:
        try: wrc(G,o,save[o:o+4])
        except OSError: pass
wrc(G,4,struct.pack('<H',7)); print('restored: cmd %s bars %s'%(rdc(G,4,2).hex(),rdc(G,16,24).hex()))
sys.path.insert(0,'/tmp'); from g5regs import *
print('RBBM %08x CONFIG_MEMSIZE %08x CONFIG_CNTL %08x D1CRTC %08x D2CRTC %08x MC_STATUS? GB_PIPE_SELECT %08x'%(rd(0xe40),rd(0xf8),rd(0xe0),rd(0x6080),rd(0x6880),rd(0x402c)))
