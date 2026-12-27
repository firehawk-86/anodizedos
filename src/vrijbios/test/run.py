#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build and run all user space tests of the free ATOM image.

usage: run.py <output directory> [mutations]
Needs the kernel tree and the radeonhd source, see the Makefile (K=, RHD=)."""
import argparse
import concurrent.futures as cf
import os
import random
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, '..', 'gen_vbios.py')
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '..'))
import gen_vbios as gen                                             # noqa: E402

out = os.path.abspath(sys.argv[1])
mutations = int(sys.argv[2]) if len(sys.argv) > 2 else 0
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print('%s: %s' % ('PASS' if ok else 'FAIL', text))


subprocess.run(['make', '-s', '-j6', 'O=' + os.path.join(out, 'build')], cwd=HERE, check=True)
os.makedirs(out + '/build', exist_ok=True)
kernel = {}
for line in subprocess.run([out + '/build/offsets'], capture_output=True, text=True, check=True).stdout.split('\n'):
    if line:
        kind, name, val = line.split()
        kernel[kind, name] = int(val)
say(all(kernel['C', n] == i for n, i in {**gen.CMD_INDEX, **gen.FORBIDDEN}.items()) and kernel['C', 'COUNT'] == gen.CMD_COUNT,
    'command table numbers as in the kernel header atombios.h')
say(all(kernel['D', n] == i for n, i in gen.DATA_INDEX.items()) and kernel['D', 'COUNT'] == gen.DATA_COUNT,
    'data table numbers as in atombios.h')

# default image, and one with every option changed
variants = {'default': ([], 0), 'coherent': (['--coherent'], 1),
            'clocks': (['--sclk', '648', '--mclk', '774'], 0)}
for name, (args, coherent) in variants.items():
    d = '%s/%s' % (out, name)
    os.makedirs(d, exist_ok=True)
    image = d + '/vbios-1002-7244.bin'
    subprocess.run([sys.executable, '-B', GEN, '-o', image, '--listing', d + '/tables.txt'] + args, check=True,
                   stdout=subprocess.DEVNULL)
    img = open(image, 'rb').read()
    u16 = lambda p: struct.unpack_from('<H', img, p)[0]             # noqa: E731
    rom, pcir = u16(0x48), u16(0x18)
    say(img[:2] == b'\x55\xaa' and img[2] * 512 == len(img) >= 0x4000 and sum(img) & 255 == 0 and
        img[rom + 4:rom + 8] == b'ATOM' and img[0x30:0x3a] == b' 761295520' and
        img[pcir:pcir + 4] == b'PCIR' and (u16(pcir + 4), u16(pcir + 6)) == (0x1002, 0x7244) and img[pcir + 0x14] == 0,
        '%s: header, PCI id, magic, size, checksum' % name)
    cmd, data = u16(rom + 0x1E), u16(rom + 0x20)
    say(all(u16(u16(data + 4 + 2 * gen.DATA_INDEX[n])) == kernel['S', n]
            for n in ('FirmwareInfo', 'GPIO_I2C_Info', 'SupportedDevicesInfo')), '%s: data table sizes as the kernel structs' % name)
    say(not any(u16(cmd + 4 + 2 * i) for i in gen.FORBIDDEN.values()), '%s: no clock, voltage, memory or fan table' % name)
    r = subprocess.run([out + '/build/test', d, str(coherent), '60'], capture_output=True, text=True, timeout=55)
    open(d + '/test.log', 'w').write(r.stdout + r.stderr)
    if name == 'default':
        print(r.stdout, end='')
    say(r.returncode == 0, '%s: %s' % (name, r.stdout.strip().split('\n')[-1]))


def mutate(seed):
    """change one byte of one table's code; the test must notice"""
    rnd = random.Random(seed)
    img = bytearray(open(out + '/clocks/vbios-1002-7244.bin', 'rb').read())
    u16 = lambda p: struct.unpack_from('<H', img, p)[0]             # noqa: E731
    cmd = u16(u16(0x48) + 0x1E)
    name = rnd.choice([n for n in gen.CMD_INDEX if n not in ('ASIC_Init', 'EnableCRTCMemReq', 'EnableSpreadSpectrumOnPPLL')])
    start = u16(cmd + 4 + 2 * gen.CMD_INDEX[name])
    pos = start + rnd.randrange(6, u16(start))
    bit = 1 << rnd.randrange(8)
    img[pos] ^= bit
    d = '%s/mut/%d' % (out, seed)
    os.makedirs(d, exist_ok=True)
    open(d + '/vbios-1002-7244.bin', 'wb').write(img)
    try:
        r = subprocess.run([out + '/build/test', d, '0', '20'], capture_output=True, timeout=10).returncode
    except subprocess.TimeoutExpired:
        r = 'hang'
    os.remove(d + '/vbios-1002-7244.bin')
    os.rmdir(d)
    # the instruction that holds this byte, from the generator's listing
    text = ''
    for t in gen.command_tables(argparse.Namespace(coherent=False, tmdsa_macro=0x00A00513, lvtma_macro=0x00F1061D)):
        if t.name == name:
            text = [i[2] for i in t.listing if i[1] and i[0] <= pos - start][-1]
            text += ' (byte %d of the instruction)' % (pos - start - [i[0] for i in t.listing if i[1] and i[0] <= pos - start][-1])
    return r, '%s+%04X bit %02X: %s' % (name, pos - start, bit, text)


if mutations:
    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(mutate, range(mutations)))
    missed = [w for r, w in res if r == 0]
    print('one flipped bit in a table: %d of %d noticed; not noticed:\n  %s' % (len(res) - len(missed), len(res), '\n  '.join(sorted(missed))))
sys.exit(bad != 0)
