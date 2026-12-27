# SPDX-License-Identifier: MIT
"""Small assembler for ATOM command tables.

The encoding follows the interpreter in the Linux kernel
(drivers/gpu/drm/radeon/atom.c and atom.h). Only opcodes that this interpreter
implements are offered; there is nothing here for MC, PLL-index or FB space.
"""
import struct

ARG_REG, ARG_PS, ARG_WS, ARG_ID, ARG_IMM = 0, 1, 2, 4, 5
# source alignment codes of atom.h
DWORD, WORD0, WORD8, WORD16, BYTE0, BYTE8, BYTE16, BYTE24 = range(8)
# first opcode of each group; the destination space is added to it
GROUP = dict(MOVE=1, AND=7, OR=13, SHIFT_LEFT=19, SHIFT_RIGHT=25, ADD=43,
             SUB=49, COMPARE=60, TEST=74, CLEAR=84, MASK=92, XOR=103)
DST_ADD = {ARG_REG: 0, ARG_PS: 1, ARG_WS: 2}
JUMPS = dict(JMP=67, JE=68, JB=69, JA=70, JBE=71, JAE=72, JNE=73)


class Operand:
    def __init__(self, arg, idx, align=DWORD, text=''):
        self.arg, self.idx, self.align, self.text = arg, idx, align, text

    def size(self):
        return 4 if self.align == DWORD else 2 if self.align <= WORD16 else 1

    def __str__(self):
        return self.text


def REG(addr, name=None):
    """32 bit register, given as byte offset like in the AMD guide."""
    assert addr % 4 == 0 and 0 < addr < 0x40000
    return Operand(ARG_REG, addr // 4, DWORD, name or '[%04X]' % addr)


def WS(i):
    return Operand(ARG_WS, i, DWORD, 'ws%d' % i)


def PSD(off):
    """dword of the parameter struct, by byte offset"""
    assert off % 4 == 0
    return Operand(ARG_PS, off // 4, DWORD, 'ps.l[%d]' % off)


def PSW(off):
    assert off % 2 == 0
    return Operand(ARG_PS, off // 4, WORD16 if off % 4 else WORD0, 'ps.w[%d]' % off)


def PSB(off):
    return Operand(ARG_PS, off // 4, BYTE0 + off % 4, 'ps.b[%d]' % off)


def ID(off):
    """dword inside the selected data table"""
    return Operand(ARG_ID, off, DWORD, 'data[%d]' % off)


def IMM(v):
    return Operand(ARG_IMM, v & 0xFFFFFFFF, None, '0x%X' % (v & 0xFFFFFFFF))


class Table:
    """One command table: 6 byte header plus byte code."""

    def __init__(self, name, frev, crev, ps_bytes, ws_dwords=0, comment=''):
        self.name, self.frev, self.crev = name, frev, crev
        self.ps, self.ws, self.comment = ps_bytes, ws_dwords, comment
        self.code = bytearray()
        self.labels, self.fixups, self.listing = {}, [], []
        self.nlabel = 0

    # --- low level ---
    def _pos(self):
        return 6 + len(self.code)

    def _put(self, data, text):
        self.listing.append((self._pos(), bytes(data), text))
        self.code += data

    @staticmethod
    def _index(o):
        return struct.pack('<H', o.idx) if o.arg in (ARG_REG, ARG_ID) else bytes([o.idx])

    @staticmethod
    def _imm(v, size):
        assert 0 <= v < 1 << (8 * size), hex(v)
        return struct.pack({4: '<I', 2: '<H', 1: '<B'}[size], v)

    def _check(self, o):
        if o.arg == ARG_WS:
            assert o.idx < self.ws, '%s: ws%d not allocated' % (self.name, o.idx)
        if o.arg == ARG_PS:
            assert o.idx * 4 < self.ps, '%s: ps outside struct' % self.name

    def op(self, name, dst, src, andmask=None):
        self._check(dst)
        self._check(src)
        size = dst.size()
        align = src.align
        if src.arg == ARG_IMM:
            align = {4: DWORD, 2: WORD0, 1: BYTE0}[size]
        assert align is not None
        srcsize = 4 if align == DWORD else 2 if align <= WORD16 else 1
        assert srcsize == size, '%s: size mismatch in %s %s,%s' % (self.name, name, dst, src)
        pos = {4: 0, 2: dst.align - WORD0, 1: dst.align - BYTE0}[size]
        out = bytearray([GROUP[name] + DST_ADD[dst.arg], src.arg | align << 3 | pos << 6])
        out += self._index(dst)
        if name == 'MASK':
            out += self._imm(andmask & 0xFFFFFFFF, size)
        out += self._imm(src.idx, size) if src.arg == ARG_IMM else self._index(src)
        text = '%-7s %s, %s' % (name, dst, src)
        if name == 'MASK':
            text = 'MASK    %s = (%s & 0x%08X) | %s' % (dst, dst, andmask & 0xFFFFFFFF, src)
        self._put(out, text)

    # --- instructions ---
    def move(self, d, s): self.op('MOVE', d, s)
    def and_(self, d, s): self.op('AND', d, s)
    def or_(self, d, s): self.op('OR', d, s)
    def add(self, d, s): self.op('ADD', d, s)
    def sub(self, d, s): self.op('SUB', d, s)
    def compare(self, d, s): self.op('COMPARE', d, s)
    def test(self, d, s): self.op('TEST', d, s)

    def _shift(self, name, d, n):
        self._check(d)
        assert d.align == DWORD and 0 <= n < 32
        self._put(bytes([GROUP[name] + DST_ADD[d.arg], 0]) + self._index(d) + bytes([n]),
                  '%s %s, %d' % (name, d, n))

    def shl(self, d, n): self._shift('SHIFT_LEFT', d, n)
    def shr(self, d, n): self._shift('SHIFT_RIGHT', d, n)

    def clear(self, d):
        self._check(d)
        assert d.align == DWORD
        self._put(bytes([GROUP['CLEAR'] + DST_ADD[d.arg], 0]) + self._index(d), 'CLEAR   %s' % d)

    def delay_us(self, n):
        assert 0 < n < 256
        self._put(bytes([81, n]), 'DELAY   %d us' % n)

    def reg_block(self, n):
        self._put(bytes([58]) + struct.pack('<H', n), 'REGBLOCK 0x%X' % n)

    def data_block(self, n):
        self._put(bytes([102, n]), 'DATABLOCK %d' % n)

    def eot(self): self._put(b'\x5b', 'EOT')

    # --- flow ---
    def newlabel(self, hint='L'):
        self.nlabel += 1
        return '%s%d' % (hint, self.nlabel)

    def label(self, name):
        assert name not in self.labels
        self.labels[name] = self._pos()
        self.listing.append((self._pos(), b'', name + ':'))

    def jump(self, cond, label):
        self.fixups.append((len(self.code) + 1, label))
        self._put(bytes([JUMPS[cond], 0, 0]), '%-7s %s' % (cond, label))

    def switch(self, src, cases):
        """cases: {byte value: label}; falls through when nothing matches"""
        self._check(src)
        assert src.size() == 1
        out = bytearray([66, src.arg | src.align << 3]) + self._index(src)
        for val, label in cases.items():
            out += bytes([0x63, val])
            self.fixups.append((len(self.code) + len(out), label))
            out += b'\0\0'
        out += b'\x5a\x5a'
        self._put(out, 'SWITCH  %s {%s}' % (src, ', '.join('%d:%s' % c for c in cases.items())))

    # --- small helpers ---
    def load(self, ws, part):
        """zero extended word or byte into a workspace dword"""
        self.clear(ws)
        low = Operand(ws.arg, ws.idx, BYTE0 if part.size() == 1 else WORD0, ws.text + '.lo')
        self.op('MOVE', low, part)

    def mask(self, reg, value, bits):
        """radeonhd's RHDRegMask(reg, value, bits); value may be a workspace dword"""
        if isinstance(value, int):
            assert value & ~bits == 0
            value = IMM(value)
        self.op('MASK', reg, value, ~bits)

    def wait(self, reg, bits, value, tries, step_us, w1, w2):
        """poll until (reg & bits) == value, at most tries * step_us"""
        loop, done = self.newlabel('wait'), self.newlabel('ready')
        self.move(w1, IMM(tries))
        self.label(loop)
        self.move(w2, reg)
        self.and_(w2, IMM(bits))
        self.compare(w2, IMM(value))
        self.jump('JE', done)
        self.delay_us(step_us)
        self.sub(w1, IMM(1))
        self.compare(w1, IMM(0))
        self.jump('JNE', loop)
        self.label(done)

    def crtc_block(self, ps_byte):
        """CRTC2 registers are the CRTC1 registers + 0x800 (guide, chapter 2.8)"""
        first = self.newlabel('crtc')
        self.compare(ps_byte, IMM(0))
        self.jump('JE', first)
        self.reg_block(0x800 // 4)
        self.label(first)

    # --- result ---
    def bytes(self):
        code = bytearray(self.code)
        for pos, label in self.fixups:
            struct.pack_into('<H', code, pos, self.labels[label])
        assert self.ws < 64 and self.ps % 4 == 0 and self.ps < 0x80
        return struct.pack('<HBBBB', 6 + len(code), self.frev, self.crev, self.ws, self.ps) + bytes(code)

    def text(self):
        out = ['%s  (rev %d.%d, ps %d bytes, ws %d dwords)' % (self.name, self.frev, self.crev, self.ps, self.ws)]
        out += ['    ; ' + l.strip() for l in self.comment.strip().splitlines()]
        final = self.bytes()
        for pos, data, text in self.listing:
            if data:
                out.append('  %04X  %-36s %s' % (pos, final[pos:pos + len(data)].hex(), text))
            else:
                out.append('        ' + text)
        return '\n'.join(out)
