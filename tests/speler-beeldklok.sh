#!/bin/bash
# speler-beeldklok.sh: does the X1900 in the G5 really send out a picture? Only reads registers of the card, changes nothing. Exit 0 = the picture clock runs, 1 = it stands still.
# X can say "Monitor is On" while the frame counter stands still; then everything that waits for vsync through OpenGL hangs.
cd "$(dirname "$0")/.."; timeout 15 tests/g5ssh 'sudo python3 -I -c "
import mmap,struct,os,time,sys
f=os.open(\"/sys/bus/pci/devices/0000:0a:00.0/resource2\",os.O_RDONLY); m=mmap.mmap(f,0x10000,mmap.MAP_SHARED,mmap.PROT_READ)
r=lambda o: struct.unpack(\"<I\",m[o:o+4])[0]
irq=lambda: sum(int(x) for l in open(\"/proc/interrupts\") if \"radeon\" in l for x in l.split()[1:3])
a,i=r(0x60a4),irq(); p={r(0x60a0) for n in range(200)}; time.sleep(1); b,j=r(0x60a4),irq()
print(\"CRTC1 control %#x, frame counter %d -> %d in 1 s, %d different scan positions\"%(r(0x6080),a,b,len(p)))
print(\"P1PLL_CNTL %#x, P2PLL_CNTL %#x, PCLK_CRTC1_CNTL %#x, radeon interrupts +%d\"%(r(0x450),r(0x454),r(0x480),j-i))
ok=a!=b or len(p)>3; print(\"picture clock RUNS\" if ok else \"picture clock STANDS STILL\"); sys.exit(not ok)"'
