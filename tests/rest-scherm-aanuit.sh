#!/bin/bash
# EMULATOR (or the G5, only after the owner's yes): screen off and on twice, then see whether X still answers and draws
export DISPLAY=:0; f() { sudo -n true && sudo python3 -I - <<'P'
import mmap,struct,glob,time
d=[p for p in glob.glob('/sys/bus/pci/devices/*') if open(p+'/vendor').read().strip()=='0x1002' and open(p+'/class').read().startswith('0x03')][0]
f=open(d+'/resource2','rb'); m=mmap.mmap(f.fileno(),0x10000,mmap.MAP_SHARED,mmap.PROT_READ); r=lambda a:struct.unpack_from('<I',m,a)[0]
a=r(0x60a4); time.sleep(.5); print('  P1PLL_CNTL %08x, frames in 0.5 s: %d'%(r(0x450),r(0x60a4)-a))
P
}
echo "before"; f
for i in 1 2; do timeout 10 xset dpms force off; echo "off: rc $?"; sleep 2; f; timeout 10 xset dpms force on; echo "on: rc $?"; sleep 2; f; done
timeout 5 xset q >/dev/null; echo "X answers: rc $?"; sudo dmesg | tail -2
