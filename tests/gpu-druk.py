#!/usr/bin/python3
"""gpu-druk.py [SECONDS]: how busy an ATI card of the R300-R500 time is (run as root on the Mac; only reads). The card has one register, RBBM_STATUS, whose bits say which part is at work this moment; this looks a few hundred times a second."""
import glob, mmap, struct, sys, time
T = float(sys.argv[1]) if len(sys.argv) > 1 else 8
d = [p for p in glob.glob("/sys/bus/pci/devices/*") if open(p + "/class").read().startswith("0x0300") and open(p + "/vendor").read().strip() == "0x1002"][0]
f = open(d + "/resource2", "rb"); m = memoryview(mmap.mmap(f.fileno(), 0x10000, prot=mmap.PROT_READ)).cast("I")
rd = lambda r: struct.unpack("<I", struct.pack("=I", m[r // 4]))[0]
B = {31: "whole drawing part", 20: "corners (VAP)", 22: "textures (TAM)", 19: "pixels written (RB3D)", 16: "commands (CP)"}   # places from r300d.h in the kernel
n = 0; c = dict.fromkeys(B, 0); print("RBBM_STATUS now 0x%08x" % rd(0xE40)); t = time.time(); p = time.process_time()
while time.time() - t < T:
    v = rd(0xE40); n += 1
    for b in B: c[b] += v >> b & 1
    time.sleep(.003)
print(n, "looks;", ", ".join("%s %d%%" % (B[b], round(100 * c[b] / n)) for b in B), "; own cost %.1f%% of one processor" % (100 * (time.process_time() - p) / T))
