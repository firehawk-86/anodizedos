#!/usr/bin/python3
"""kaart-kleur.py: (on the G5, as root) how the display part of the Radeon HD reads a picture: byte order, form of the pixels, colour table. Only reads registers; with the word tabel it also reads the colour table back, for which it sets the place to read from. The shutdown picture was green instead of black (2026-12-31): black with alpha 255, so alpha is read as green, or the green colour table is wrong"""
import glob, mmap, os, sys
p = [d for d in glob.glob("/sys/bus/pci/devices/*") if open(d + "/vendor").read().strip() == "0x1002" and open(d + "/class").read().startswith("0x03")][0]
T = "tabel" in sys.argv; f = os.open(p + "/resource2", (os.O_RDWR if T else os.O_RDONLY) | os.O_SYNC); m = memoryview(mmap.mmap(f, 0x20000, mmap.MAP_SHARED, mmap.PROT_READ | (mmap.PROT_WRITE if T else 0))).cast("I")
lees = lambda a: int.from_bytes(m[a // 4].to_bytes(4, sys.byteorder), "little")
R = {"enable": 0x6800, "control": 0x6804, "lut10": 0x6808, "swap": 0x680c, "address": 0x6810, "pitch": 0x6818, "lutctl": 0x6a00, "mask": 0x69f8, "black": 0x6a08, "white": 0x6a14}
for n, o in enumerate((0, 0xc00, 0x9800, 0xa400, 0xb000, 0xbc00)):
    w = {k: lees(a + o) for k, a in R.items()}; aan = lees(0x6e70 + o) & 1
    if aan or w["enable"] & 1: print(f"screen {n}: on={aan}", *(f"{k}={v:08x}" for k, v in w.items()), "| order", ("as it is", "in 16", "in 32", "in 64")[w["swap"] & 3], "red/green/blue/alpha from", *(w["swap"] >> s & 3 for s in (4, 6, 8, 10)))
    if T and aan:   # 30_COLOR: ten bits each of red, green and blue; the place moves on by itself
        m[(0x69e4 + o) // 4] = 0; t = [lees(0x69f0 + o) for _ in range(256)]
        print("  table (red green blue, of 1023) at 0, 1, 34, 128, 255:", *(f"{t[i] >> 20 & 1023}/{t[i] >> 10 & 1023}/{t[i] & 1023}" for i in (0, 1, 34, 128, 255)))
