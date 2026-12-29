#!/usr/bin/python3 -I
"""stap-g5.py lees | proef MHZ WAY...: my own memory clock step (AMD's public M56 guide) straight on the registers, for a card whose picture memory is lost anyway: no X, nothing drawing.
WAY = letters: s chip DLLs asleep and in reset meanwhile, r chip DLLs reset afterwards, y mclk/yclk synchronised afterwards, d self refresh and DLL reset of the memory chips, D only the DLL reset afterwards, m memory clock off the PLL meanwhile, n no refresh meanwhile, - nothing"""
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
def idle():
    for _ in range(2000):
        if mr(0) & 2: return True
        us(1)
    return False
def cmd(c): mw(0x76, c); us(5)
def fouten():
    if not idle(): return 'no answer'
    for i in range(16): wr(0, 0x8ffff000 + 4 * i); wr(4, i)
    us(50)
    if not idle(): return 'no answer to writing'
    A = [0] + [1 << b for b in range(2, 28)] + [(i << 20) + 0x1354 for i in range(0, 256, 4)]; slecht = 0
    for x in (0, 0xffffffff):
        for a in A: wr(0, a | 0x80000000); wr(4, (a + 4) * 0x9e3779b1 & 0xffffffff ^ x)
        us(20)
        if not idle(): return 'no answer to writing'
        for a in A:
            wr(0, a | 0x80000000); slecht += rd(4) != (a + 4) * 0x9e3779b1 & 0xffffffff ^ x
    return slecht
def stap(div, w):
    p, pwr, rf, mrs, npl = pr(4), pr(0xa), mr(0xa), mr(0xe0) & 0xffff, (mr(0x6a), mr(0x6b)); pwr = pwr & ~0xff00 | 0x10
    if 'n' in w: mw(0xa, rf | 1 << 21)
    if 'd' in w: cmd(2 << 16 | 0x100); cmd(4 << 16)
    if 's' in w: pw(0xa, (pwr | 0xff00) & ~0x10); us(10)
    pw(6, pr(6) | 2); pw(5, pr(5) & ~0x3f | 1)
    if 'm' in w: p &= ~(1 << 26); pw(4, p); us(5)
    p |= 1 << 25; pw(4, p); us(5); p |= 1; pw(4, p); us(5); p = p & ~0x1ffc | div; pw(4, p); us(5); p &= ~1; pw(4, p); us(500); p &= ~(1 << 25); pw(4, p); us(10)
    if 'm' in w: p |= 1 << 26; pw(4, p); us(10)
    pw(6, pr(6) & ~2)
    if 'y' in w: [mw(0x6a + i, npl[i] & ~0x30 | 0x10) for i in (0, 1)]; us(20)
    if 's' in w or 'r' in w: pw(0xa, (pwr | 0xf000) & ~0x10); us(20); pw(0xa, pwr & ~0x10); us(200); pw(0xa, pwr); us(20)
    if 'y' in w: [mw(0x6a + i, npl[i]) for i in (0, 1)]; us(5)
    if 'd' in w: cmd(0); us(20)
    if 'd' in w or 'D' in w: cmd(2 << 16 | 0x100); cmd(1 << 16 | mrs | 0x100); us(50); cmd(2 << 16 | 0x100); cmd(1 << 20 | 1 << 16 | mrs); us(100)
    if 'n' in w: mw(0xa, rf)
    us(100)
def stand(): return 'PLL 4 %08x = %.0f MHz, CLK 5 %08x 6 %08x a %08x, MC 0 %02x 77 %08x 6a %08x %08x e0 %08x e1 %08x 0a %08x, 0e40 %08x' % (pr(4), mhz(pr(4)), pr(5), pr(6), pr(0xa), mr(0), mr(0x77), mr(0x6a), mr(0x6b), mr(0xe0), mr(0xe1), mr(0xa), rd(0xe40))
print(stand(), flush=True)
if sys.argv[1:2] == ['proef']:
    os.sched_setscheduler(0, os.SCHED_FIFO, os.sched_param(50)); m = int(sys.argv[2]); div = 3 << 2 | 177 << 5 if m == 600 else 2 << 2 | (round(m / 4.5) - 1) << 5
    print('now', fouten(), 'wrong of 182', flush=True)
    for w in sys.argv[3:]: stap(div, w); print('%-6s %4.0f MHz: %s wrong' % (w, mhz(pr(4)), fouten()), flush=True)
    print(stand())
if sys.argv[1:2] == ['vaak']:   # vaak N MHZ WAY...: N times from 600 to MHZ and back; every time from where the last one left it
    import collections
    os.sched_setscheduler(0, os.SCHED_FIFO, os.sched_param(50)); n, m = int(sys.argv[2]), int(sys.argv[3]); laag = 3 << 2 | 177 << 5; hoog = 2 << 2 | (round(m / 4.5) - 1) << 5
    for w in sys.argv[4:]:
        stap(laag, 'rD'); a, b = collections.Counter(), collections.Counter()
        for _ in range(n): stap(hoog, w); a[fouten()] += 1; stap(laag, w); b[fouten()] += 1
        print('%-6s %d x %d MHz: %s   back at 600: %s' % (w, n, m, dict(a), dict(b)), flush=True)
if sys.argv[1:2] == ['wek']:   # out of self refresh again
    os.sched_setscheduler(0, os.SCHED_FIFO, os.sched_param(50)); dr = mr(0x60); print('MC 60 %08x' % dr)
    def cke(): mw(0x60, dr ^ 1 << 13); us(50); mw(0x60, dr); us(50)
    def clr(): mw(0x60, dr | 1 << 20); us(50); mw(0x60, dr); us(50)
    def dyn(): mw(0x60, dr ^ 1 << 12); us(200); mw(0x60, dr); us(50)
    def rf(): mw(0xa, mr(0xa) | 1 << 21); us(100); mw(0xa, mr(0xa) & ~(1 << 21)); us(200)
    for n, g in (('nothing', []), ('refresh command', [lambda: cmd(3 << 16), lambda: cmd(3 << 16)]), ('nop end', [lambda: cmd(1 << 20)]), ('refresh off and on', [rf]), ('dll timer', [clr]), ('dynamic cke', [dyn]), ('cke', [cke]), ('cke, clear, refresh', [cke, clr, lambda: cmd(3 << 16)])):
        [x() for x in g]; stap(3 << 2 | 177 << 5, 'syD'); e = fouten(); print('%-22s %s wrong' % (n, e), flush=True)
        if e == 0: break
