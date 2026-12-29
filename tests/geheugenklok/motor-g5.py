#!/usr/bin/python3 -I
"""motor-g5.py lees | proef MHZ WAY [N] | terug WAY: the engine clock of the X1950 XT by ways from AMD's public M56 guide only (CLKIND 0 to 3 and 0x24). Root, no X, network log on: a wrong way can hang the Mac.
The ROM of the Mac leaves SPLL_SW_DIR_CONTROL (CLKIND 2) at 0: the chip itself does reset and lock, with the times of SPLL_TIME, and says in SPLL_CHG_STATUS (bit 29) when it is done.
WAY: h = write only the new divider and wait; b = to the bus clock first, then the divider, then back, each time waiting for the chip; s = as b, but software does reset and lock while the engine runs on the bus clock (the order of Linux' own si.c and radeon_bios.c for newer cards).
29-12: after h the registers say 574 and done, but the engine STAYS on the bus clock (100 MHz, picture 1.54 times too wide): always measure the real speed (reken-g5.py: 213.5 = 573.8 MHz). N times to MHZ and back to 503."""
import ctypes, glob, mmap, os, struct, sys, time
d = [p for p in glob.glob('/sys/bus/pci/devices/*/') if open(p + 'vendor').read().strip() == '0x1002' and open(p + 'device').read().strip() == '0x7244' and open(p + 'class').read().startswith('0x03')][0]
f = open(d + 'resource2', 'r+b', buffering=0); mm = mmap.mmap(f.fileno(), 0x10000); R = (ctypes.c_uint32 * 0x4000).from_buffer(mm)
sw = (lambda v: struct.unpack('<I', struct.pack('>I', v))[0]) if sys.byteorder == 'big' else (lambda v: v)
rd = lambda r: sw(R[r // 4])
def wr(r, v): R[r // 4] = sw(v & 0xffffffff)
def pr(i): wr(8, i & 0x3f); return rd(0xc)
def pw(i, v): wr(8, (i & 0x3f) | 0x80); wr(0xc, v); rd(0xc); wr(8, i & 0x3f)
def mr(i): wr(0x70, 0x7f0000 | i); v = rd(0x74); wr(0x70, 0); return v
def mw(i, v): wr(0x70, 0xff0000 | i); wr(0x74, v); wr(0x70, 0)
def us(n): t = time.perf_counter() + n * 1e-6; [0 for _ in iter(lambda: time.perf_counter() < t, False)]
mhz = lambda v: 27 * ((v >> 5 & 255) + 1) / ((v >> 2 & 7) + 1) / 2
KMSG = open('/dev/kmsg', 'w', buffering=1) if sys.argv[1:2] == ['proef'] else None
def zeg(t): print(t, flush=True); KMSG and KMSG.write('trial: engine ' + t + '\n')
def klaar(wat):
    for i in range(3000):
        if pr(0) & 1 << 29: return i
        us(1)
    zeg('NOT READY after ' + wat + ': %08x' % pr(0)); return None
def schrijf(v, wat): pw(0, v & ~(1 << 29)); us(2); return klaar(wat) is not None
def stap(fb, w):
    v = pr(0); n = v & ~0x1fe0 | (fb - 1) << 5
    if w == 'h': return schrijf(n, 'divider')
    if w == 's':
        v &= ~(1 << 29); n &= ~(1 << 29); B = 1 << 25
        if not schrijf(v | B, 'bypass'): return False
        m = pr(2); pw(2, m | 1); pw(0, v | B | 1); us(20); pw(0, n | B | 1); us(20); pw(0, n | B); us(500); pw(2, m & ~1); us(5)
        return klaar('lock') is not None and schrijf(n, 'end of bypass')
    return schrijf(v | 1 << 25, 'bypass') and schrijf(n | 1 << 25, 'divider') and schrijf(n, 'end of bypass')
def stand(): return 'CLK 0 %08x = %.1f MHz, 1 %08x 2 %08x 3 %08x 24 %08x, busy %08x' % (pr(0), mhz(pr(0)), pr(1), pr(2), pr(3), pr(0x24), rd(0xe40))
def begin():
    v = pr(0)
    if v & 0x1ffe != 148 << 5 | 3 << 2 or v & 1 or pr(2) & 1: sys.exit('the card is not as the ROM of the Mac leaves it: nothing done. ' + stand())
    if rd(0xe40) & 1 << 31: sys.exit('the card is busy: nothing done')
def proef(m, w, n):
    begin(); zeg(stand()); doel = round(m * 8 / 27)
    for i in range(n):
        zeg('%s %d/%d to %.1f' % (w, i + 1, n, 27 * doel / 8)); os.sync()
        if not stap(doel, w): return False
        a = pr(0); r = rd(0xe40)
        if i < n - 1 and not stap(149, w): return False
        if a & 0x1fe0 != (doel - 1) << 5: zeg('the divider did not stay: %08x' % a); return False
    zeg('good: ' + stand()); return True
def terug(w):
    if klaar('nothing') is None: return False
    ok = stap(149, w); print(stand()); return ok
if __name__ == '__main__' and sys.argv[1:2] == ['terug']: sys.exit(not terug((sys.argv[2:] or ['s'])[0]))
if __name__ == '__main__' and sys.argv[1:2] == ['proef']:
    import subprocess
    if subprocess.run(['pgrep', '-x', 'Xorg'], capture_output=True).returncode == 0: sys.exit('X is running: nothing done')
    m = float(sys.argv[2]); assert 503 <= m <= 594 and sys.argv[3] in ('h', 'b', 's'); sys.exit(not proef(m, sys.argv[3], int((sys.argv[4:] or ['1'])[0])))
elif __name__ == '__main__': print(stand())
