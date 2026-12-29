#!/usr/bin/python3 -I
"""motor-nep.py: motor-g5.py on a simulated card. In it the chip does its own PLL protocol; under software control the output does not follow the bypass bit without SPLL_CTLREQ, and a register read while the engine has no clock is a hang (what the start of 2026-12-28 22:20 showed). After a new divider the output stays on the bus clock until the bypass bit goes from 1 to 0 (measured on the G5 2026-12-29, way h: 100 MHz)."""
import re, sys
src = open(__file__.replace('motor-nep', 'motor-g5')).read(); a = src.index('d = [p for p'); b = src.index('def pr(i)')
class Hang(Exception): pass
class Kaart:
    def __init__(s): s.c = {0: 0x2100128c, 1: 1, 2: 0, 3: 0xd, 0x24: 0x1f42000}; s.t = 0; s.klaar = 0; s.i = 0; s.uit = 0; s.fout = []; s.stil = False; s.bus = 0
    def rd(s, r):
        if s.stil: raise Hang('register read without an engine clock')
        if r == 0xc:
            v = s.c.get(s.i & 63, 0); return v | (1 << 29 if s.t >= s.klaar else 0) if s.i & 63 == 0 else v
        return 0x10000140
    def wr(s, r, v):
        if r == 8: s.i = v; return
        if r != 0xc or not s.i & 0x80: return
        k = s.i & 63; o = s.c.get(k, 0)
        if k == 0:
            if s.t < s.klaar: s.fout.append('written before the chip was ready')
            if s.c[2] & 1:
                if v & 1 and not s.uit: s.stil = True      # PLL in reset, output still on it
            else:
                if (o ^ v) & 0x1ffc: s.bus = 1
                if o >> 25 & 1 and not v >> 25 & 1: s.bus = 0
                s.uit = v >> 25 & 1; s.klaar = s.t + (90 if (o ^ v) & 0x1ffc else 1)
            v &= ~(1 << 29)
        s.c[k] = v
K = Kaart(); stil = lambda *a: None
code = src[:a] + 'def us(n): K.t += n\n' + src[b:]
code = re.sub(r"\ndef us\(n\).*for _ in iter.*", '', code)
g = {'__name__': 'nep', '__file__': 'nep', 'K': K, 'rd': lambda r: K.rd(r), 'wr': lambda r, v: K.wr(r, v)}; sys.argv = ['nep']; exec(compile(code, 'motor-g5.py', 'exec'), g); g['zeg'] = stil; g['os'].sync = stil
slecht = 0
for w in 'hbs':
    for m in (503, 520, 547, 574, 594): K.__init__(); ok = g['proef'](m, w, 5); c = g['mhz'](K.c[0]); c = 100 if K.bus or K.uit else c; r = ok and not K.fout and abs(c - m) < 2; slecht += r != (w != 'h' or m == 503); print(w, m, '%.1f' % c, 'good' if r else 'WRONG', K.fout[:2])
K.__init__(); pr, pw = g['pr'], g['pw']; naam = 'the order that hung the G5 at 22:20'
try:
    v = pr(0); pw(2, 1); pw(1, 1); v |= 1 << 25; pw(0, v); v |= 1; pw(0, v); pw(0, v); print(naam, 'is NOT found by this card'); slecht += 1
except Hang as e: print(naam, '-> found:', e)
sys.exit(slecht)
