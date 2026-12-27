#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""For every register in the tables: which sources have this address, and under what name.
usage: sources.py <M56 guide as text> <rhd_regs.h> <r500_reg.h> <radeon_reg.h> <rv515d.h>"""
import argparse
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gen_vbios as gen                                             # noqa: E402

guide = {}
for m in re.finditer(r'(\w+) +- +\w+ +- +\d+ +bits +- +DISPDEC:(0x[0-9A-Fa-f]+)', open(sys.argv[1], errors='replace').read()):
    guide.setdefault(int(m[2], 16), m[1])
rhd = {}
for m in re.finditer(r'(\w+)\s*=\s*(0x[0-9A-Fa-f]+)\s*,?([^\n]*)', open(sys.argv[2], errors='replace').read()):
    rhd.setdefault(int(m[2], 16), m[1] + (' (guess)' if 'guess' in m[3].lower() else ''))
kern = {}
for m in re.finditer(r'#\s*define\s+(\w+)\s+(0x[0-9A-Fa-f]+)', open(sys.argv[3], errors='replace').read()):
    if m[1].startswith('AVIVO_') and int(m[2], 16) >= 0x300:
        kern.setdefault(int(m[2], 16), m[1])

m = re.search(r'define\s+RADEON_BIOS_0_SCRATCH\s+0x0010\b', open(sys.argv[4], errors='replace').read())
if m:
    kern[0x10] = 'RADEON_BIOS_0_SCRATCH'
for m in re.finditer(r'#\s*define\s+(D1MODE_\w+)\s+(0x[0-9A-Fa-f]+)', open(sys.argv[5], errors='replace').read()):
    kern.setdefault(int(m[2], 16), m[1])
rhd.pop(0x10, None)                 # another chip's register with the same number

regs = {}
opt = argparse.Namespace(coherent=True, tmdsa_macro=0, lvtma_macro=0)
for t in gen.command_tables(opt):
    for _, data, text in t.listing:
        for name in re.findall(r'\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b', text):
            regs.setdefault(name, None)
objs = [o for o in vars(gen).values() if hasattr(o, 'arg')] + list(gen.PCLK_CRTC.values())
for o in list(gen.PLL.values()) + [gen.Dac('A'), gen.Dac('B'), gen.Tmds('TMDSA'), gen.Tmds('LVTMA')]:
    objs += [v for v in vars(o).values() if hasattr(v, 'arg')]
bad = noguide = 0
for o in sorted((o for o in objs if o.text in regs), key=lambda o: o.idx):
    a = o.idx * 4
    n = sum(a in s for s in (guide, rhd, kern))
    bad += n == 0
    noguide += a not in guide
    print('%04X %-32s %-34s %-36s %s' % (a, o.text, guide.get(a, '-'), rhd.get(a, '-'), kern.get(a, '-')))
import dump_regs                                                    # noqa: E402
for first, last in dump_regs.RANGES:
    for a in range(first, last + 4, 4):
        if not any(a in s or a - 0x800 in s for s in (guide, rhd, kern)):
            print('%04X is read by dump_regs.py but in no source' % a)
            bad += 1
print('not in the guide: %d, without any source: %d' % (noguide, bad))
sys.exit(bad != 0)
