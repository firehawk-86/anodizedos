"""vlakken.py (root, only reads): the 8 surface registers of the card: pieces of its memory in which everything the processor writes is turned around"""
import mmap, os, struct, glob
d = "/sys/bus/pci/devices/0000:0a:00.0/"; n = [i for i, l in enumerate(open(d + "resource")) if int(l.split()[0], 16) and int(l.split()[1], 16) - int(l.split()[0], 16) + 1 <= 1 << 17 and not int(l.split()[2], 16) & 1][0]
f = os.open(d + "resource%d" % n, os.O_RDONLY | os.O_SYNC); m = mmap.mmap(f, 0x2000, prot=mmap.PROT_READ); r = lambda a: struct.unpack("<I", m[a:a + 4])[0]
print("resource%d SURFACE_CNTL %08x" % (n, r(0xB00)))
for i in range(8):
    lo, hi, inf = r(0xB04 + 16 * i), r(0xB08 + 16 * i), r(0xB0C + 16 * i)
    if hi or inf: print("%d: %6.2f .. %6.2f MB  info %08x  swap %s" % (i, lo / 1048576, (hi + 1) / 1048576, inf, {0: "none", 1 << 20: "per 2", 2 << 20: "per 4"}.get(inf & 3 << 20, "both")))
