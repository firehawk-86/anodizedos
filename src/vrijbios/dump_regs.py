#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read (never write) the display registers of a Radeon X1900 and explain them.

On the G5, as root, booted WITHOUT a BIOS file so that everything still is as
the Mac firmware left it:   python3 dump_regs.py > firmware.txt
On any PC, from a saved file:   python3 dump_regs.py --file firmware.txt
Two files side by side:         python3 dump_regs.py --compare after.txt expected.txt

The mapping is opened read only, so a mistake here cannot change the card."""
import argparse
import glob
import mmap
import os
import sys

# guide: CRTC, graphics, DAC, TMDSA, LVTMA, hotplug and DDC pins; rhd_regs.h and
# r500_reg.h: PLL and scaler. No status registers that change by reading.
RANGES = [(0x00F8, 0x00F8), (0x0400, 0x041C), (0x0430, 0x045C), (0x0480, 0x0484)]
for o in (0, 0x800):
    RANGES += [(a + o, b + o) for a, b in (
        (0x6000, 0x600C), (0x6020, 0x602C), (0x6080, 0x6088), (0x6098, 0x6098), (0x60B4, 0x60B4), (0x60E0, 0x60E8),
        (0x6100, 0x6104), (0x6110, 0x6110), (0x6120, 0x6120), (0x6144, 0x6144), (0x6528, 0x6528), (0x6548, 0x654C),
        (0x6580, 0x6594), (0x659C, 0x659C), (0x65A4, 0x65A4), (0x65B0, 0x65B0), (0x65C0, 0x65C0), (0x65CC, 0x65CC),
        (0x65D4, 0x65D8))]
for o in (0, 0x200):
    RANGES += [(a + o, b + o) for a, b in (
        (0x7800, 0x7804), (0x7820, 0x7828), (0x7838, 0x7840), (0x7850, 0x785C))]
RANGES += [(0x7880, 0x788C), (0x7894, 0x7894), (0x78D0, 0x78D0), (0x78D8, 0x78D8), (0x7904, 0x7904), (0x790C, 0x7910),
           (0x7A80, 0x7A8C), (0x7A94, 0x7A94), (0x7AD0, 0x7AD0), (0x7AD8, 0x7AD8), (0x7B00, 0x7B04), (0x7B0C, 0x7B14)]


def read_card():
    for dev in glob.glob('/sys/bus/pci/devices/*'):
        def ident(n):
            return int(open(dev + '/' + n).read(), 16)
        if ident('vendor') == 0x1002 and ident('device') == 0x7244:
            break
    else:
        sys.exit('no PCI device 1002:7244 found')
    if not open(dev + '/config', 'rb').read(6)[4] & 2:
        sys.exit('%s: memory access is off in the PCI command register, not reading' % dev)
    driver = os.path.basename(os.path.realpath(dev + '/driver')) if os.path.exists(dev + '/driver') else 'none'
    print('# %s driver %s' % (os.path.basename(dev), driver))
    if driver == 'radeon':
        print('# WARNING: radeon has changed these registers, this is not the firmware state')
    # registers are PCI BAR 2, little endian
    fd = os.open(dev + '/resource2', os.O_RDONLY)
    try:
        m = mmap.mmap(fd, 0x10000, prot=mmap.PROT_READ, flags=mmap.MAP_SHARED)
    except OSError as e:
        sys.exit('cannot map the registers (%s). With radeon loaded the kernel needs the boot option iomem=relaxed' % e)
    words = memoryview(m).cast('I')                 # one 32 bit access per register
    regs = {}
    for first, last in RANGES:
        for a in range(first, last + 4, 4):
            v = words[a // 4]
            regs[a] = int.from_bytes(v.to_bytes(4, sys.byteorder), 'little')
    return regs


def explain(r):
    def note(s):
        print('# ' + s)
    if r[0xF8] in (0, 0xFFFFFFFF):
        note('CONFIG_MEMSIZE is %08X: the card does not answer, do not go on' % r[0xF8])
        return
    note('memory %d MB' % (r[0xF8] >> 20))
    for n in (0, 1):
        c, p = 0x800 * n, 0x10 * n
        if not r[0x6080 + c] & 1:
            note('head %d: off' % (n + 1))
            continue
        ht, vt = r[0x6000 + c] + 1, r[0x6020 + c] + 1
        hb, vb = r[0x6004 + c], r[0x6024 + c]
        hs, vs = r[0x6008 + c] >> 16, r[0x6028 + c] >> 16
        hd, vd = (hb & 0xFFFF) - (hb >> 16), (vb & 0xFFFF) - (vb >> 16)
        hss, vss = ht - (hb >> 16), vt - (vb >> 16)
        pll = r[0x480 + 4 * n] >> 16 & 1
        ref, post = r[0x404 + 0x10 * pll] & 0x3FF, r[0x43C + 8 * pll] & 0x7F
        fb = r[0x430 + 4 * pll]
        mhz = 27.0 * ((fb >> 16 & 0x7FF) + (fb & 0xF) / 10) / ref / post if ref and post else 0
        mode = '%.2f %d %d %d %d %d %d %d %d %s %s' % (
            mhz, hd, hss, hss + hs, ht, vd, vss, vss + vs, vt, '-' if r[0x600C + c] & 1 else '+', '-' if r[0x602C + c] & 1 else '+')
        outs = [name for name, sel, en, bits in (
            ('dfp3', 0x7A84, 0x7B10, 1), ('dfp1', 0x7884, 0x7910, 1), ('crt1', 0x7804, 0x7800, 1), ('crt2', 0x7A04, 0x7A00, 1))
            if r[en] & bits and (r[sel] & 1) == n]
        note('head %d: PLL%d, outputs %s, mode for predict: %s' % (n + 1, pll + 1, ' '.join(outs) or 'none', mode))
    note('PLL analog setting: PLL1 %08X PLL2 %08X (0 = never set, our table then copies the other one)' % (r[0x448], r[0x44C]))
    for name, tx, macro, ours, opt in (('TMDSA (dfp1)', 0x7910, 0x790C, 0x00A00513, '--tmdsa-macro'),
                                       ('LVTMA (dfp3)', 0x7B10, 0x7B0C, 0x00F1061D, '--lvtma-macro')):
        used = r[tx] & 1
        note('%s: %s, drive strength %08X (image default %08X), %s' % (
            name, 'in use' if used else 'not in use', r[macro], ours, 'incoherent' if r[tx] >> 28 & 1 else 'coherent'))
        if used and r[macro] != ours:
            note('   differs: build the image with %s 0x%08X' % (opt, r[macro]))
        if used and not r[tx] >> 28 & 1:
            note('   the firmware runs coherent: build the image with --coherent')
    for n, b in (('A', 0x7800), ('B', 0x7A00)):
        note('DAC %s: %s, CONTROL1 %08X (bandgap and white level, kept)' % (n, 'on' if r[b] & 1 else 'off', r[b + 0x54]))


def load(path):
    regs = {}
    for line in open(path):
        f = line.split()
        if len(f) >= 2 and len(f[0]) == 4 and line[0] != '#':
            regs[int(f[0], 16)] = int(f[1], 16)
    return regs


def compare(a, b):
    n = 0
    for first, last in RANGES:
        for r in range(first, last + 4, 4):
            if r in a and r in b and a[r] != b[r]:
                n += 1
                print('%04X %08X %08X differing bits %08X' % (r, a[r], b[r], a[r] ^ b[r]))
    print('# %d registers differ' % n)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--file', help='explain a saved dump instead of reading the card')
    ap.add_argument('--compare', nargs=2, help='list the registers that differ between two dumps')
    opt = ap.parse_args()
    if opt.compare:
        compare(*map(load, opt.compare))
        return
    if opt.file:
        regs = load(opt.file)
    else:
        regs = read_card()
        for a in sorted(regs):
            print('%04X %08X' % (a, regs[a]))
    explain(regs)


if __name__ == '__main__':
    main()
