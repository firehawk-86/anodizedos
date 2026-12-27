#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate a free ATOM image for the Mac Radeon X1900 (R580, PCI 1002:7244).

The Mac firmware initialises the card but its ROM has no ATOM tables. This
program writes a small image with our own tables, so that the unchanged Linux
radeon driver can set modes. Nothing in here comes from a card maker's BIOS.

Sources, named at each table:
  guide   AMD "M56 Register Reference Guide" (public, 2007), same display block
  rhd     radeonhd X driver, MIT licence, Copyright 2007-2009 Luc Verhaegen,
          Matthias Hopf, Egbert Eich, Advanced Micro Devices, Inc. (LICENSE)
  kernel  Linux drivers/gpu/drm/radeon (table layouts, register names, what is
          called when)

What the image never touches: engine clock, memory clock, voltage, fan, memory
timing. Those command tables do not exist, so the driver's calls do nothing.
"""
import argparse
import struct
import sys

from atomasm import (ID, IMM, PSB, PSD, PSW, REG, WS, Table)

# ---------------------------------------------------------------- registers
# CRTC1; CRTC2 is +0x800. Names and bits: guide 2.7/2.8.
H_TOTAL = REG(0x6000, 'D1CRTC_H_TOTAL')
H_BLANK = REG(0x6004, 'D1CRTC_H_BLANK_START_END')
H_SYNC_A = REG(0x6008, 'D1CRTC_H_SYNC_A')
H_SYNC_A_CNTL = REG(0x600C, 'D1CRTC_H_SYNC_A_CNTL')
V_TOTAL = REG(0x6020, 'D1CRTC_V_TOTAL')
V_BLANK = REG(0x6024, 'D1CRTC_V_BLANK_START_END')
V_SYNC_A = REG(0x6028, 'D1CRTC_V_SYNC_A')
V_SYNC_A_CNTL = REG(0x602C, 'D1CRTC_V_SYNC_A_CNTL')
CRTC_CONTROL = REG(0x6080, 'D1CRTC_CONTROL')
BLANK_CONTROL = REG(0x6084, 'D1CRTC_BLANK_CONTROL')
INTERLACE_CONTROL = REG(0x6088, 'D1CRTC_INTERLACE_CONTROL')
BLACK_COLOR = REG(0x6098, 'D1CRTC_BLACK_COLOR')
COUNT_CONTROL = REG(0x60B4, 'D1CRTC_COUNT_CONTROL')
MASTER_UPDATE_LOCK = REG(0x60E0, 'D1MODE_MASTER_UPDATE_LOCK')
CRTC_UPDATE_LOCK = REG(0x60E8, 'D1CRTC_UPDATE_LOCK')
GRPH_UPDATE = REG(0x6144, 'D1GRPH_UPDATE')
# Scaler: not in the guide; rhd_regs.h, where some names are marked "guess".
OVERSCAN_LR = REG(0x6588, 'D1MODE_EXT_OVERSCAN_LEFT_RIGHT')
OVERSCAN_TB = REG(0x658C, 'D1MODE_EXT_OVERSCAN_TOP_BOTTOM')
SCL_ENABLE = REG(0x6590, 'D1SCL_ENABLE')
SCL_TAP = REG(0x6594, 'D1SCL_TAP_CONTROL')
MODE_CENTER = REG(0x659C, 'D1MODE_CENTER')
SCL_HVSCALE = REG(0x65A4, 'D1SCL_HVSCALE')
SCL_HFILTER = REG(0x65B0, 'D1SCL_HFILTER')
SCL_VFILTER = REG(0x65C0, 'D1SCL_VFILTER')
SCL_UPDATE = REG(0x65CC, 'D1SCL_UPDATE')
SCL_DITHER = REG(0x65D4, 'D1SCL_DITHER')
SCL_FLIP = REG(0x65D8, 'D1SCL_FLIP_CONTROL')

BIOS_0_SCRATCH = REG(0x0010, 'BIOS_0_SCRATCH')   # kernel radeon_reg.h


class Pll:
    """Pixel PLL registers. Not in the guide: rhd_regs.h and kernel r500_reg.h."""

    def __init__(self, n):
        def r(name, one, two):
            return REG((one, two)[n - 1], 'PLL%d_%s' % (n, name))
        self.n = n
        self.ref_div_src = r('REF_DIV_SRC', 0x400, 0x410)
        self.ref_div = r('REF_DIV', 0x404, 0x414)
        self.update_lock = r('UPDATE_LOCK', 0x408, 0x418)
        self.update_cntl = r('UPDATE_CNTL', 0x40C, 0x41C)
        self.fb_div = r('FB_DIV', 0x430, 0x434)
        self.post_div_src = r('POST_DIV_SRC', 0x438, 0x440)
        self.post_div = r('POST_DIV', 0x43C, 0x444)
        self.analog = r('EXT_CNTL', 0x448, 0x44C)
        self.cntl = r('CNTL', 0x450, 0x454)
        self.ss = r('INT_SS_CNTL', 0x458, 0x45C)


PLL = {n: Pll(n) for n in (1, 2)}
PCLK_CRTC = {n: REG(0x480 + 4 * (n - 1), 'PCLK_CRTC%d_CNTL' % n) for n in (1, 2)}


class Dac:
    """guide 2.9, DACA 0x7800 and DACB 0x7A00 (same layout)"""

    def __init__(self, letter):
        base = {'A': 0x7800, 'B': 0x7A00}[letter]
        for name, off in dict(ENABLE=0x00, SOURCE_SELECT=0x04, SYNC_TRISTATE_CONTROL=0x20,
                              SYNC_SELECT=0x24, AUTODETECT_CONTROL=0x28,
                              AUTODETECT_INT_CONTROL=0x38, FORCE_OUTPUT_CNTL=0x3C,
                              FORCE_DATA=0x40, POWERDOWN=0x50, CONTROL1=0x54, CONTROL2=0x58,
                              COMPARATOR_ENABLE=0x5C, COMPARATOR_OUTPUT=0x60).items():
            setattr(self, name, REG(base + off, 'DAC%s_%s' % (letter, name)))


class Tmds:
    """guide 2.9 (TMDSA 0x7880) and 2.10 (LVTMA 0x7A80)"""

    def __init__(self, name):
        base, tx = {'TMDSA': (0x7880, 0x7904), 'LVTMA': (0x7A80, 0x7B04)}[name]
        self.lvtma = name == 'LVTMA'

        def r(n, a):
            setattr(self, n, REG(a, name + '_' + n))
        r('CNTL', base)
        r('SOURCE_SELECT', base + 0x04)
        r('COLOR_FORMAT', base + 0x08)
        r('FORCE_OUTPUT_CNTL', base + 0x0C)
        r('BIT_DEPTH_CONTROL', base + 0x14)
        r('DCBALANCER_CONTROL', base + 0x50)
        r('DATA_SYNCHRONIZATION', base + 0x58)
        r('TRANSMITTER_ENABLE', tx)
        r('MACRO_CONTROL', tx + 0x08)
        r('TRANSMITTER_CONTROL', tx + 0x0C)
        if self.lvtma:
            r('MODE', 0x7B00)
            r('REG_TEST_OUTPUT', 0x7B14)
            # guide: no TX0_ENABLE bit here, but a clock and a 4th data channel
            self.single, self.dual = 0x003E, 0x3E3E
        else:
            self.single, self.dual = 0x001F, 0x1F1F


# ---------------------------------------------------------------- CRTC tables
def enable_crtc():
    t = Table('EnableCRTC', 1, 1, 4, 3, """
        rhd: rhd_crtc.c D1Power/D1CRTCDisable, D2 the same. guide: D1CRTC_CONTROL.
        Difference: D1GRPH_ENABLE is left to the kernel, which writes it itself.
        Clearing bit 24 on enable is needed: rv515_mc_stop leaves it set.""")
    t.crtc_block(PSB(0))
    t.compare(PSB(1), IMM(0))
    t.jump('JE', 'off')
    t.mask(CRTC_CONTROL, 0, 0x01000000)             # allow display reads
    t.mask(CRTC_CONTROL, 1, 1)                      # master enable
    t.eot()
    t.label('off')
    t.mask(CRTC_CONTROL, 0x01000000, 0x01000000)    # stop display reads
    t.test(CRTC_CONTROL, IMM(1))
    t.jump('JE', 'end')
    t.move(WS(0), CRTC_CONTROL)
    t.and_(WS(0), IMM(0x300))
    t.mask(CRTC_CONTROL, 0, 0x301)                  # disable at once
    t.wait(CRTC_CONTROL, 0x10000, 0, 500, 100, WS(1), WS(2))
    t.mask(CRTC_CONTROL, WS(0), 0x300)              # disable point as it was
    t.label('end')
    t.eot()
    return t


def enable_crtc_memreq():
    t = Table('EnableCRTCMemReq', 1, 1, 4, 0, """
        guide: D1CRTC_CONTROL bit 24. The kernel does not call this on R580.""")
    t.crtc_block(PSB(0))
    t.compare(PSB(1), IMM(0))
    t.jump('JE', 'off')
    t.mask(CRTC_CONTROL, 0, 0x01000000)
    t.eot()
    t.label('off')
    t.mask(CRTC_CONTROL, 0x01000000, 0x01000000)
    t.eot()
    return t


def blank_crtc():
    t = Table('BlankCRTC', 1, 1, 8, 0, """
        rhd: rhd_crtc.c D1Blank. guide: D1CRTC_BLANK_CONTROL, D1CRTC_BLACK_COLOR.
        The colour parameters are ignored, black is black (the kernel passes 0).""")
    t.crtc_block(PSB(0))
    t.move(BLACK_COLOR, IMM(0))
    t.compare(PSB(1), IMM(0))
    t.jump('JE', 'show')
    t.mask(BLANK_CONTROL, 0x100, 0x100)
    t.eot()
    t.label('show')
    t.mask(BLANK_CONTROL, 0, 0x100)
    t.eot()
    return t


def _sync_misc(t, misc, tmp):
    """ATOM_MODE_MISC_INFO (kernel atombios.h) to the sync and interlace registers.

    guide: SYNC_A_CNTL bit 0 = active low, bit 16 = composite sync. rhd writes
    (Flags & V_NHSYNC) and (Flags & V_NVSYNC) there, 8 and 2 instead of 1, so
    it never sets the polarity bit. The guide is followed here.
    """
    t.load(tmp, misc)
    t.shr(tmp, 1)
    t.and_(tmp, IMM(1))
    t.move(H_SYNC_A_CNTL, tmp)
    t.load(tmp, misc)
    t.test(tmp, IMM(0x40))
    t.jump('JE', 'nocomp')
    t.op('OR', H_SYNC_A_CNTL, IMM(0x10000))
    t.label('nocomp')
    t.load(tmp, misc)
    t.shr(tmp, 2)
    t.and_(tmp, IMM(1))
    t.move(V_SYNC_A_CNTL, tmp)
    t.load(tmp, misc)
    t.shr(tmp, 7)
    t.and_(tmp, IMM(1))
    t.move(INTERLACE_CONTROL, tmp)
    # rhd: "should only be set to 1 on 30bpp DVI modes"
    t.mask(COUNT_CONTROL, 0, 1)


def set_crtc_dtd():
    t = Table('SetCRTC_UsingDTDTiming', 1, 1, 24, 5, """
        rhd: rhd_crtc.c DxModeSet, guide: D1CRTC_H_TOTAL and following.
        The counters start at the sync pulse. The kernel passes the EDID detailed
        timing fields; with border b the first blank pixel after the picture is at
        total - (syncoffset - b) and the last one ends at blanking - b - syncoffset.
        D1MODE_DATA_FORMAT (interlace) and the viewport are written by the kernel.""")
    t.crtc_block(PSB(20))
    t.mask(CRTC_CONTROL, 0, 0x01000000)
    for total, blank, sync, size, blanking, offset, width, border in (
            (H_TOTAL, H_BLANK, H_SYNC_A, 0, 2, 8, 10, 18),
            (V_TOTAL, V_BLANK, V_SYNC_A, 4, 6, 12, 14, 19)):
        t.load(WS(0), PSW(blanking))
        t.load(WS(1), PSW(offset))
        t.load(WS(2), PSB(border))
        t.load(WS(3), PSW(size))
        t.add(WS(3), WS(0))                 # total
        t.move(WS(4), WS(3))
        t.sub(WS(4), IMM(1))
        t.move(total, WS(4))
        t.sub(WS(3), WS(1))
        t.add(WS(3), WS(2))                 # blank start
        t.sub(WS(0), WS(2))
        t.sub(WS(0), WS(1))                 # blank end
        t.shl(WS(0), 16)
        t.or_(WS(0), WS(3))
        t.move(blank, WS(0))
        t.load(WS(0), PSW(width))
        t.shl(WS(0), 16)
        t.move(sync, WS(0))                 # start 0, end = width
    _sync_misc(t, PSW(16), WS(0))
    t.eot()
    return t


def set_crtc_timing():
    t = Table('SetCRTC_Timing', 1, 1, 24, 4, """
        As SetCRTC_UsingDTDTiming, from absolute positions like rhd DxModeSet.
        On R580 the kernel only calls this for TV-out, which this image lacks.
        The overscan bytes are ignored (the kernel counts them in the display size).""")
    t.crtc_block(PSB(18))
    t.mask(CRTC_CONTROL, 0, 0x01000000)
    for reg_total, blank, sync, total, disp, start, width in (
            (H_TOTAL, H_BLANK, H_SYNC_A, 0, 2, 4, 6),
            (V_TOTAL, V_BLANK, V_SYNC_A, 8, 10, 12, 14)):
        t.load(WS(0), PSW(total))
        t.load(WS(1), PSW(start))
        t.load(WS(2), PSW(disp))
        t.move(WS(3), WS(0))
        t.sub(WS(3), IMM(1))
        t.move(reg_total, WS(3))
        t.sub(WS(0), WS(1))                 # blank end = total - sync start
        t.add(WS(2), WS(0))                 # blank start = total + disp - sync start
        t.shl(WS(0), 16)
        t.or_(WS(0), WS(2))
        t.move(blank, WS(0))
        t.load(WS(0), PSW(width))
        t.shl(WS(0), 16)
        t.move(sync, WS(0))
    _sync_misc(t, PSW(16), WS(0))
    t.eot()
    return t


def update_double_buffer():
    t = Table('UpdateCRTC_DoubleBufferRegisters', 1, 1, 4, 0, """
        guide: D1MODE_MASTER_UPDATE_LOCK, D1CRTC_UPDATE_LOCK, D1GRPH_UPDATE.
        rhd sets modes without any lock. So "lock" and "unlock" both only clear
        locks that something else (rv515_mc_stop, firmware) may have left.""")
    t.crtc_block(PSB(0))
    t.mask(MASTER_UPDATE_LOCK, 0, 1)
    t.mask(CRTC_UPDATE_LOCK, 0, 1)
    t.mask(GRPH_UPDATE, 0, 0x10000)
    t.eot()
    return t


def set_overscan():
    t = Table('SetCRTC_OverScan', 1, 1, 12, 0, """
        rhd: rhd_crtc.c DxScaleSet, left<<16|right and top<<16|bottom.""")
    t.crtc_block(PSB(8))
    t.move(OVERSCAN_LR, PSD(0))
    t.move(OVERSCAN_TB, PSD(4))
    t.eot()
    return t


def enable_scaler():
    t = Table('EnableScaler', 1, 1, 4, 0, """
        rhd: rhd_crtc.c DxScaleSet. The kernel asks for "disable" by default.
        Expansion uses rhd's values, with register names rhd calls guesses; it is
        only reached when the user selects a scaling mode.""")
    t.crtc_block(PSB(0))
    t.compare(PSB(1), IMM(2))
    t.jump('JE', 'full')
    t.move(SCL_ENABLE, IMM(0))
    t.move(SCL_TAP, IMM(0))
    t.compare(PSB(1), IMM(1))
    t.jump('JE', 'center')
    t.move(MODE_CENTER, IMM(2))
    t.eot()
    t.label('center')
    t.move(MODE_CENTER, IMM(1))
    t.eot()
    t.label('full')
    t.move(MODE_CENTER, IMM(0))
    t.move(SCL_UPDATE, IMM(0))
    t.move(SCL_FLIP, IMM(0))
    t.move(SCL_ENABLE, IMM(1))
    t.move(SCL_HVSCALE, IMM(0x00010001))
    t.move(SCL_TAP, IMM(0x101))
    t.move(SCL_HFILTER, IMM(0x00030100))
    t.move(SCL_VFILTER, IMM(0x00030100))
    t.move(SCL_DITHER, IMM(0x1010))
    t.eot()
    return t


def select_crtc_source():
    t = Table('SelectCRTC_Source', 1, 1, 4, 1, """
        guide: DACx/TMDSA/LVTMA_SOURCE_SELECT. rhd does the same writes in
        DACSet, TMDSASet and TMDSBSet. Device numbers: kernel atombios.h.""")
    t.load(WS(0), PSB(0))
    t.and_(WS(0), IMM(1))
    t.switch(PSB(1), {0: 'crt1', 4: 'crt2', 3: 'dfp1', 9: 'dfp3'})
    t.eot()
    for label, reg, bits in (('crt1', Dac('A').SOURCE_SELECT, 0x3),
                             ('crt2', Dac('B').SOURCE_SELECT, 0x3),
                             ('dfp1', Tmds('TMDSA').SOURCE_SELECT, 0x10101),
                             ('dfp3', Tmds('LVTMA').SOURCE_SELECT, 0x10101)):
        t.label(label)
        t.mask(reg, WS(0), bits)
        t.eot()
    return t


# ---------------------------------------------------------------- pixel clock
def set_pixel_clock():
    t = Table('SetPixelClock', 1, 2, 12, 4, """
        rhd: rhd_pll.c R500PLL1Set, R500PLL1SetLow, PLL1Calibrate, R500PLLCRTCGrab
        and R500PLL1Power(SHUTDOWN); PLL2 the same. Dividers come from the kernel.
        The analog setting (EXT_CNTL: charge pump, loop filter) for R580 is in none
        of the sources; rhd keeps what the firmware set and so does this table. If
        the firmware left it 0 for one PLL, the other PLL's value is used.
        Revision 1.2: the kernel then also passes "pixel clock 0", PLL off.""")
    w_ref, w_fb, w1, w2 = (WS(i) for i in range(4))
    t.compare(PSB(8), IMM(0))
    t.jump('JE', 'pll1')
    t.compare(PSB(8), IMM(1))
    t.jump('JE', 'pll2')
    t.eot()                                             # no such PLL
    for n in (1, 2):
        p, other = PLL[n], PLL[3 - n]
        t.label('pll%d' % n)
        t.compare(PSW(0), IMM(0))
        t.jump('JE', 'off%d' % n)
        # never program a zero divider
        for part in (PSW(2), PSW(4), PSB(6)):
            t.compare(part, IMM(0))
            t.jump('JE', 'end%d' % n)
        t.mask(p.ss, 0, 1)                              # spread spectrum off
        t.move(p.ref_div_src, IMM(1))                   # crystal
        t.move(p.post_div_src, IMM(0))                  # run on the reference
        t.move(p.update_lock, IMM(1))
        t.load(w_ref, PSW(2))
        t.move(p.ref_div, w_ref)
        t.load(w_fb, PSW(4))
        t.shl(w_fb, 16)
        t.move(w1, p.fb_div)
        t.and_(w1, IMM(0x30))
        t.or_(w_fb, w1)
        t.move(p.fb_div, w_fb)
        t.load(w1, PSB(6))
        t.and_(w1, IMM(0x7F))
        t.mask(p.post_div, w1, 0x7F)
        t.move(w1, p.analog)
        t.compare(w1, IMM(0))
        t.jump('JNE', 'analog%d' % n)
        t.move(w1, other.analog)
        t.label('analog%d' % n)
        t.move(p.analog, w1)
        t.mask(p.update_cntl, 0x10000, 0x10000)         # no automatic reset
        t.mask(p.cntl, 0, 4)                            # do not bypass calibration
        t.mask(p.cntl, 0, 2)                            # power up
        t.mask(p.cntl, 0x2000, 0x2000)                  # reset anti glitch logic
        t.delay_us(2)
        t.mask(p.cntl, 0, 0x2000)
        t.mask(p.cntl, 3, 3)                            # reset and power down
        t.delay_us(2)
        t.move(p.update_lock, IMM(0))
        t.mask(p.update_cntl, 0, 1)
        t.mask(p.cntl, 0, 2)
        t.delay_us(2)
        t.mask(p.cntl, 1, 1)                            # calibrate
        t.delay_us(2)
        t.mask(p.cntl, 0, 1)
        t.wait(p.cntl, 0x300000, 0x300000, 2000, 100, w1, w2)
        t.move(p.post_div_src, IMM(1))                  # run on the PLL
        # give the CRTC this PLL; the PLL it had must run while switching
        t.compare(PSB(10), IMM(0))
        t.jump('JE', 'grab%d_1' % n)
        for crtc in (2, 1):
            pclk = PCLK_CRTC[crtc]
            tag = '%d_%d' % (n, crtc)
            t.label('grab' + tag)
            t.move(w2, pclk)
            t.mask(pclk, 0x10000 if n == 2 else 0, 0x10000)
            t.test(w2, IMM(0x10000))
            t.jump('JE', 'had1_' + tag)
            for had in (2, 1):
                old = PLL[had].cntl
                if had == 1:
                    t.label('had1_' + tag)
                t.move(w1, old)
                t.and_(w1, IMM(3))
                t.compare(w1, IMM(0))
                t.jump('JE', 'end%d' % n)
                t.mask(old, 0, 3)
                t.delay_us(10)
                t.mask(old, w1, 3)
                t.eot()
        t.label('off%d' % n)
        t.mask(p.cntl, 1, 1)
        t.delay_us(2)
        t.mask(p.cntl, 2, 2)
        t.delay_us(200)
        t.label('end%d' % n)
        t.eot()
    return t


# ---------------------------------------------------------------- DVI outputs
def tmds_encoder(name, table, opt):
    """TMDS1EncoderControl (TMDSA) and TMDS2EncoderControl (LVTMA in TMDS mode)"""
    r = Tmds(name)
    macro = opt.lvtma_macro if r.lvtma else opt.tmdsa_macro
    t = Table(table, 1, 3 if opt.coherent else 2, 8, 0, """
        rhd: %s. guide: %s registers.
        The CRTC choice is in SelectCRTC_Source. Dither and truncation are off, as
        in rhd and as the kernel's zero parameters ask.
        Drive strength (MACRO_CONTROL): %s
        Clock mode: %s""" % (
        'rhd_lvtma.c TMDSBSet, TMDSBVoltageControl' if r.lvtma else 'rhd_tmds.c TMDSASet, TMDSAVoltageControl',
        name,
        'as left by the firmware' if macro is None else
        '0x%08X, rhd list for R580 (0x7249)' % macro if macro in (0x00A00513, 0x00F1061D) else
        '0x%08X, given on the command line' % macro,
        'as the kernel asks (coherent)' if opt.coherent else 'incoherent, the rhd default'))
    t.compare(PSB(3), IMM(0))
    t.jump('JE', 'off')
    if r.lvtma:
        t.mask(r.MODE, 1, 1)                                # TMDS, not LVDS
    t.mask(r.TRANSMITTER_CONTROL, 0, 0x0000000C)            # no hotplug overrides
    t.mask(r.TRANSMITTER_ENABLE, 0, 0x00070000)
    t.mask(r.CNTL, 0, 0x00000010)
    t.mask(r.TRANSMITTER_ENABLE, 0, 0x3E3E if r.lvtma else 0x1D1F)
    t.mask(r.BIT_DEPTH_CONTROL, 0, 0x00010101)              # no bit reduction
    t.mask(r.BIT_DEPTH_CONTROL, 0x04000000, 0x04000000)     # reset temporal dither
    t.delay_us(2)
    t.mask(r.BIT_DEPTH_CONTROL, 0, 0x04000000)
    if r.lvtma:
        t.mask(r.BIT_DEPTH_CONTROL, 0, 0xF0000000)          # rhd: "not documented"
    t.mask(r.CNTL, 0x00001000, 0x00011000)                  # phase reset, RGB 4:4:4
    t.move(r.COLOR_FORMAT, IMM(0))                          # 24 bit
    t.test(PSB(2), IMM(1))                                  # PANEL_ENCODER_MISC_DUAL
    t.jump('JE', 'single')
    t.mask(r.CNTL, 0x01000000, 0x01000000)
    t.jump('JMP', 'link')
    t.label('single')
    t.mask(r.CNTL, 0, 0x01000000)
    t.label('link')
    t.mask(r.FORCE_OUTPUT_CNTL, 0, 1)
    t.mask(r.DCBALANCER_CONTROL, 1, 1)
    if r.lvtma:
        t.mask(r.REG_TEST_OUTPUT, 0x00200000, 0x00200000)   # rhd: all R5xx
    if macro is not None:
        t.move(r.MACRO_CONTROL, IMM(macro))
    t.mask(r.TRANSMITTER_CONTROL, 0x10, 0x10)               # use IDCLK
    if r.lvtma:
        t.mask(r.TRANSMITTER_CONTROL, 0x20000000, 0x20000000)
    if opt.coherent:
        t.test(PSB(2), IMM(2))                              # PANEL_ENCODER_MISC_COHERENT
        t.jump('JE', 'incoherent')
        t.mask(r.TRANSMITTER_CONTROL, 0, 0x10000000)
        t.jump('JMP', 'clock')
        t.label('incoherent')
    t.mask(r.TRANSMITTER_CONTROL, 0x10000000, 0x10000000)
    t.label('clock')
    if r.lvtma:
        t.mask(r.TRANSMITTER_CONTROL, 0, 0x03FF0000)        # no LVDS clock pattern
        t.mask(r.TRANSMITTER_CONTROL, 2, 2)                 # reset transmitter PLL
        t.delay_us(2)
        t.mask(r.TRANSMITTER_CONTROL, 0, 2)
        t.delay_us(20)
        t.mask(r.DATA_SYNCHRONIZATION, 1, 1)
        t.mask(r.DATA_SYNCHRONIZATION, 0x100, 0x100)
        t.delay_us(2)
        t.mask(r.DATA_SYNCHRONIZATION, 0, 1)
    t.eot()
    t.label('off')
    # the output table has already powered everything down
    t.mask(r.CNTL, 0, 1)
    t.eot()
    return t


def tmds_output(name, table):
    r = Tmds(name)
    t = Table(table, 1, 1, 4, 0, """
        rhd: %s. guide: %s registers.
        Single or dual link is read back from CNTL bit 24, set by the encoder table.""" % (
        'rhd_lvtma.c TMDSBPower' if r.lvtma else 'rhd_tmds.c TMDSAPower', name))

    def channels():
        t.test(r.CNTL, IMM(0x01000000))
        t.jump('JE', 'single')
        t.mask(r.TRANSMITTER_ENABLE, r.dual, r.dual)
        t.jump('JMP', 'channels')
        t.label('single')
        t.mask(r.TRANSMITTER_ENABLE, r.single, r.dual)
        t.label('channels')

    if r.lvtma:
        t.mask(r.MODE, 1, 1)
    t.compare(PSB(0), IMM(0))
    t.jump('JE', 'off')
    t.compare(PSB(0), IMM(1))
    t.jump('JNE', 'end')                                    # backlight etc: not ours
    t.mask(r.CNTL, 1, 1)
    if r.lvtma:
        channels()
        t.mask(r.TRANSMITTER_CONTROL, 1, 1)                 # transmitter PLL on
        t.delay_us(2)
        t.mask(r.TRANSMITTER_CONTROL, 0, 2)
    else:
        t.mask(r.TRANSMITTER_CONTROL, 1, 1)
        t.delay_us(20)
        t.mask(r.TRANSMITTER_CONTROL, 2, 2)                 # reset transmitter PLL
        t.delay_us(2)
        t.mask(r.TRANSMITTER_CONTROL, 0, 2)
        t.delay_us(30)
        t.mask(r.DATA_SYNCHRONIZATION, 1, 1)
        t.delay_us(2)
        t.mask(r.DATA_SYNCHRONIZATION, 0x100, 0x100)
        t.mask(r.DATA_SYNCHRONIZATION, 0, 1)
        channels()
    t.eot()
    t.label('off')
    t.mask(r.TRANSMITTER_CONTROL, 2, 2)
    t.delay_us(2)
    t.mask(r.TRANSMITTER_CONTROL, 0, 1)
    t.mask(r.TRANSMITTER_ENABLE, 0, r.dual)
    t.mask(r.CNTL, 0, 1)
    t.label('end')
    t.eot()
    return t


# ---------------------------------------------------------------- analog outputs
def dac_encoder(letter):
    r = Dac(letter)
    t = Table('DAC%dEncoderControl' % (1 if letter == 'A' else 2), 1, 1, 4, 0, """
        rhd: rhd_dac.c DACSet for VGA. guide: DAC%s registers.
        Bandgap and white level fine tuning for R580 are in none of the sources;
        rhd then keeps what is in CONTROL1 and so does this table.""" % letter)
    t.compare(PSB(3), IMM(0))
    t.jump('JE', 'end')                 # powering down is in the output table
    t.mask(r.CONTROL1, 2, 0xFF)         # VGA levels
    if letter == 'B':
        t.mask(r.CONTROL2, 0, 0xFF00)   # no TV connector
    t.mask(r.FORCE_OUTPUT_CNTL, 0x701, 0x701)
    t.mask(r.FORCE_DATA, 0, 0xFFFF)
    t.label('end')
    t.eot()
    return t


def dac_output(letter):
    r = Dac(letter)
    t = Table('DAC%dOutputControl' % (1 if letter == 'A' else 2), 1, 1, 4, 0, """
        rhd: rhd_dac.c DACPower. guide: DAC%s registers.""" % letter)
    t.compare(PSB(0), IMM(0))
    t.jump('JE', 'off')
    t.compare(PSB(0), IMM(1))
    t.jump('JNE', 'end')
    t.move(r.ENABLE, IMM(1))
    t.move(r.POWERDOWN, IMM(0))
    t.delay_us(14)
    t.mask(r.POWERDOWN, 0, 0xFFFFFF00)
    t.delay_us(2)
    t.move(r.FORCE_OUTPUT_CNTL, IMM(0))
    t.mask(r.SYNC_SELECT, 0, 0x101)
    t.move(r.SYNC_TRISTATE_CONTROL, IMM(0))
    t.eot()
    t.label('off')
    t.mask(r.FORCE_DATA, 0, 0xFFFF)
    t.mask(r.FORCE_OUTPUT_CNTL, 0x701, 0x701)
    t.move(r.POWERDOWN, IMM(0x01010100))
    t.move(r.POWERDOWN, IMM(0x01010101))
    t.move(r.ENABLE, IMM(0))
    t.label('end')
    t.eot()
    return t


def dac_load_detection():
    t = Table('DAC_LoadDetection', 1, 1, 12, 8, """
        rhd: rhd_dac.c DACSense and DACASense. guide: DACx_COMPARATOR_ENABLE and
        following. All three channels loaded = a VGA monitor; the answer goes to
        BIOS_0_SCRATCH, where the kernel's radeon_atom_dac_detect looks.
        Difference: rhd leaves POWERDOWN, FORCE_DATA and the upper half of CONTROL2
        changed; here every register is put back as it was.""")
    names = ('COMPARATOR_ENABLE', 'CONTROL1', 'CONTROL2', 'AUTODETECT_CONTROL', 'ENABLE',
             'POWERDOWN', 'FORCE_DATA')
    res = WS(7)
    for letter, dac, device, seen, clear in (('A', 0, 0x01, 0x002, 0x003),
                                             ('B', 1, 0x10, 0x200, 0x300)):
        r = Dac(letter)
        nxt = 'not' + letter
        t.compare(PSB(2), IMM(dac))
        t.jump('JNE', nxt)
        t.compare(PSW(0), IMM(device))      # CRT1 or CRT2, no TV
        t.jump('JNE', nxt)
        for i, n in enumerate(names):
            t.move(WS(i), getattr(r, n))
        t.move(r.ENABLE, IMM(1))
        t.mask(r.AUTODETECT_INT_CONTROL, 1, 1)
        t.mask(r.AUTODETECT_CONTROL, 0, 3)
        t.mask(r.CONTROL2, 0, 1)
        t.mask(r.CONTROL2, 0, 0x00FF0000)
        if letter == 'B':
            t.mask(r.CONTROL2, 0, 0x100)
        t.move(r.FORCE_DATA, IMM(0))
        t.mask(r.CONTROL2, 1, 1)
        t.mask(r.COMPARATOR_ENABLE, 0x00070000, 0x00070101)
        t.move(r.CONTROL1, IMM(0x00050802))
        t.mask(r.POWERDOWN, 0, 1)
        t.delay_us(5)
        t.mask(r.POWERDOWN, 0, 0x01010100)
        t.move(r.FORCE_DATA, IMM(0x1E6))
        t.delay_us(200)
        t.mask(r.POWERDOWN, 0x01010100, 0x01010100)
        t.delay_us(88)
        t.mask(r.POWERDOWN, 0, 0x01010100)
        t.mask(r.COMPARATOR_ENABLE, 0x100, 0x100)
        t.delay_us(100)
        t.move(res, r.COMPARATOR_OUTPUT)
        t.and_(res, IMM(0x0E))
        # put back; the comparators first, the DAC itself last
        for i in (0, 1, 2, 3, 6, 5, 4):
            t.move(getattr(r, names[i]), WS(i))
        t.mask(BIOS_0_SCRATCH, 0, clear)
        t.compare(res, IMM(0x0E))
        t.jump('JNE', 'none' + letter)
        t.mask(BIOS_0_SCRATCH, seen, clear)
        t.label('none' + letter)
        t.eot()
        t.label(nxt)
    t.eot()
    return t


# ---------------------------------------------------------------- harmless tables
def nothing(name, ps, why):
    t = Table(name, 1, 1, ps, 0, why)
    t.eot()
    return t


def get_clock(name, offset):
    t = Table(name, 1, 1, 4, 0, """
        Returns the default from FirmwareInfo, no hardware access. Without this
        table the kernel would report an uninitialised value.""")
    t.data_block(DATA_INDEX['FirmwareInfo'])
    t.move(PSD(0), ID(offset))
    t.eot()
    return t


# ---------------------------------------------------------------- data tables
# Positions in the master tables: kernel atombios.h ATOM_MASTER_LIST_OF_*;
# test/offsets.c checks them against that header.
DATA_INDEX = dict(FirmwareInfo=4, SupportedDevicesInfo=9, GPIO_I2C_Info=10, IndirectIOAccess=23)
DATA_COUNT = 34
CMD_INDEX = dict(ASIC_Init=0, EnableCRTCMemReq=6, SetPixelClock=12, DAC_LoadDetection=21,
                 TMDS2EncoderControl=22, DAC1EncoderControl=24, DAC2EncoderControl=25,
                 TMDS1EncoderControl=30, EnableScaler=33, BlankCRTC=34, EnableCRTC=35,
                 SetCRTC_Timing=39, SetCRTC_OverScan=40, SelectCRTC_Source=42,
                 UpdateCRTC_DoubleBufferRegisters=44, GetMemoryClock=47, GetEngineClock=48,
                 SetCRTC_UsingDTDTiming=49, LVTMAOutputControl=51,
                 EnableSpreadSpectrumOnPPLL=65, TMDSAOutputControl=66,
                 DAC1OutputControl=68, DAC2OutputControl=69)
CMD_COUNT = 81
# must never be in this image
FORBIDDEN = dict(SetEngineClock=10, SetMemoryClock=11, DynamicClockGating=13,
                 SpeedFanControl=57, ComputeMemoryEnginePLL=60, DynamicMemorySettings=63,
                 SetVoltage=67)


def data_table(frev, crev, body):
    return struct.pack('<HBB', 4 + len(body), frev, crev) + body


def firmware_info(opt):
    """ATOM_FIRMWARE_INFO 1.1, units of 10 kHz.

    Reference clock 27 MHz: brief, and rhd RHD_PLL_REFERENCE_DEFAULT.
    Pixel PLL 648..1100 MHz: rhd_pll.c, defaults for R5xx ("these required quite
    some testing"). Pixel clock 400 MHz: rhd RHD_PLL_MAX_DEFAULT, also the
    kernel's own default. Engine and memory clock: options, see main().
    Fields that no source gives and the kernel does not need on R580 are 0; for
    0 in the engine and memory PLL limits the kernel fills in its own defaults.
    """
    body = struct.pack('<10L', 1, opt.sclk, opt.mclk, opt.sclk, opt.mclk,
                       0, 0, 110000, 0, 0)
    body += bytes(4)                                    # temperature, padding
    body += bytes(12)                                   # reserved
    body += struct.pack('<6H', 0, 0, 0, 0, 0, 0)        # engine and memory PLL
    body += struct.pack('<4H', 40000, 0, 0, 64800)      # max pixel clock, PLL in, min out
    body += struct.pack('<3H', 0, 2700, 0) + bytes(3)   # capability, reference
    return data_table(1, 1, body)


I2C_DDC1, I2C_DDC2 = 0x01, 0x02     # our own numbers; bit 7 (hardware I2C) stays 0


def gpio_i2c_info():
    """ATOM_GPIO_I2C_INFO: the DDC pins as GPIO.

    guide: DC_GPIO_DDC1_MASK/A/EN/Y = 0x7E40/44/48/4C, DDC2 = 0x7E50.., clock in
    bit 0, data in bit 8 of each register. The table wants dword indexes.
    """
    body = b''
    for ident, base in ((I2C_DDC1, 0x7E40), (I2C_DDC2, 0x7E50)):
        mask, a, en, y = (base // 4 + i for i in range(4))
        body += struct.pack('<8H', mask, en, y, a, mask, en, y, a)
        body += bytes([ident, 0, 0, 0, 0, 8, 8, 8, 8, 0, 0])
    return data_table(1, 1, body)


def supported_devices():
    """ATOM_SUPPORTED_DEVICES_INFO_2d1 with revision 2.2.

    The kernel takes the hotplug pins from the table only when both revision
    numbers are above 1. Layout as on the real card (brief), and rhd_id.c has the
    same wiring for the X1900 XTX (0x7249, DVI_BA10_DVI_AB01):
      DVI-I 1: DDC1, HPD2, DAC A and LVTMA;  DVI-I 2: DDC2, HPD1, DAC B and TMDSA
    Entries with the same I2C number become one connector.
    """
    dvi_i = 2 << 4                      # connector type 2, low nibble = DAC number
    hpd1, hpd2, none = 0x04, 0x0A, 0xFF
    dev = {0: (dvi_i | 1, I2C_DDC1, none),      # CRT1, DAC A
           9: (dvi_i, I2C_DDC1, hpd2),          # DFP3, LVTMA
           3: (dvi_i, I2C_DDC2, hpd1),          # DFP1, TMDSA
           4: (dvi_i | 2, I2C_DDC2, none)}      # CRT2, DAC B
    body = struct.pack('<H', sum(1 << i for i in dev))
    body += b''.join(bytes(dev[i][:2]) if i in dev else b'\0\0' for i in range(16))
    body += bytes(dev[i][2] if i in dev else none for i in range(16))
    return data_table(2, 2, body)


def data_tables(opt):
    return {
        'FirmwareInfo': firmware_info(opt),
        'SupportedDevicesInfo': supported_devices(),
        'GPIO_I2C_Info': gpio_i2c_info(),
        # atom.c follows this pointer even when it is 0; an empty table is safe
        'IndirectIOAccess': data_table(1, 1, bytes(4)),
    }


def command_tables(opt):
    tables = [
        nothing('ASIC_Init', 8, """
            Does nothing on purpose. The kernel runs it when the card is not posted
            or after sleep; real initialisation sets memory timing and voltages."""),
        enable_crtc(), enable_crtc_memreq(), blank_crtc(), set_crtc_dtd(), set_crtc_timing(),
        update_double_buffer(), set_overscan(), enable_scaler(), select_crtc_source(),
        set_pixel_clock(),
        nothing('EnableSpreadSpectrumOnPPLL', 12, """
            Does nothing. There is no spread spectrum data, so the kernel never asks
            to enable it, and it disables it with its own register writes."""),
        tmds_encoder('TMDSA', 'TMDS1EncoderControl', opt),
        tmds_output('TMDSA', 'TMDSAOutputControl'),
        tmds_encoder('LVTMA', 'TMDS2EncoderControl', opt),
        tmds_output('LVTMA', 'LVTMAOutputControl'),
        dac_encoder('A'), dac_output('A'), dac_encoder('B'), dac_output('B'),
        dac_load_detection(),
        get_clock('GetEngineClock', 8), get_clock('GetMemoryClock', 12),
    ]
    assert not {t.name for t in tables} & set(FORBIDDEN)
    return tables


# ---------------------------------------------------------------- image
NAME = b'free_tables_R580_7244_r1'      # the kernel prints this, up to a space


def build(opt):
    tables = command_tables(opt)
    data = data_tables(opt)
    img = bytearray(opt.size)

    def put(pos, blob):
        assert not any(img[pos:pos + len(blob)]) and pos + len(blob) <= len(img)
        img[pos:pos + len(blob)] = blob
        return (pos + len(blob) + 3) & ~3

    # Expansion ROM header (PCI firmware specification, checks in radeon_bios.c).
    # Byte 3 is a far return, should a PC ever call it.
    put(0, b'\x55\xaa' + bytes([len(img) // 512]) + b'\xcb')
    put(0x30, b' 761295520')            # identification text that atom.c looks for
    pcir = 0x60
    put(pcir, struct.pack('<4sHHHHBBBBHHBBH', b'PCIR', 0x1002, 0x7244, 0, 0x18, 0,
                          0, 0, 3, len(img) // 512, 1, 0, 0x80, 0))
    # ATOM_ROM_HEADER, atombios.h and atom.h
    rom, msg = 0x80, 0xB0
    pos = put(msg, NAME + b'\0')
    cmd_master = pos
    data_master = cmd_master + 4 + 2 * CMD_COUNT + 2
    pos = data_master + 4 + 2 * DATA_COUNT
    cmd_ptr, data_ptr = [0] * CMD_COUNT, [0] * DATA_COUNT
    for name, blob in data.items():
        data_ptr[DATA_INDEX[name]] = pos
        pos = put(pos, blob)
    for t in tables:
        assert cmd_ptr[CMD_INDEX[t.name]] == 0
        cmd_ptr[CMD_INDEX[t.name]] = pos
        t.address = pos
        pos = put(pos, t.bytes())
    header = bytearray(0x24)
    struct.pack_into('<HBB4s', header, 0, 0x24, 1, 1, b'ATOM')
    struct.pack_into('<H', header, 0x10, msg)
    struct.pack_into('<H', header, 0x1C, pcir)
    struct.pack_into('<HH', header, 0x1E, cmd_master, data_master)
    put(rom, header)
    put(cmd_master, struct.pack('<HBB%dH' % CMD_COUNT, 4 + 2 * CMD_COUNT, 1, 1, *cmd_ptr))
    put(data_master, struct.pack('<HBB%dH' % DATA_COUNT, 4 + 2 * DATA_COUNT, 1, 1, *data_ptr))
    struct.pack_into('<H', img, 0x18, pcir)
    struct.pack_into('<H', img, 0x48, rom)
    img[-1] = -sum(img) & 0xFF
    assert sum(img) & 0xFF == 0
    return bytes(img), tables, pos


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('-o', '--output', default='vbios-1002-7244.bin')
    ap.add_argument('--listing', help='also write a readable listing of all tables')
    # The clocks the Mac firmware sets are in none of the sources. The kernel uses
    # these two only for display watermarks (rv515_bandwidth_update) and for
    # reporting; it cannot change the clocks with this image. The defaults are
    # deliberately low: too low only makes the display ask for memory earlier.
    ap.add_argument('--sclk', type=float, default=400, help='engine clock in MHz, for watermarks only')
    ap.add_argument('--mclk', type=float, default=400, help='memory clock in MHz, for watermarks only')

    def macro(v):
        return None if v == 'keep' else int(v, 0)
    # rhd has no entry for 0x7244. Both R580 cards in rhd_tmds.c use 0x00A00513;
    # for LVTMA 0x7249 uses 0x00F1061D and the 0x724B line says atombios does too.
    ap.add_argument('--tmdsa-macro', type=macro, default=0x00A00513, help='TMDSA_MACRO_CONTROL, or "keep"')
    ap.add_argument('--lvtma-macro', type=macro, default=0x00F1061D, help='LVTMA_MACRO_CONTROL, or "keep"')
    ap.add_argument('--coherent', action='store_true',
                    help='let the kernel choose the TMDS clock mode (its default is coherent)')
    opt = ap.parse_args()
    opt.sclk, opt.mclk = round(opt.sclk * 100), round(opt.mclk * 100)
    opt.size = 0x8000
    if not opt.sclk or not opt.mclk:
        ap.error('clocks must not be 0')
    img, tables, used = build(opt)
    with open(opt.output, 'wb') as f:
        f.write(img)
    if opt.listing:
        with open(opt.listing, 'w') as f:
            f.write('\n\n'.join('@%04X ' % t.address + t.text() for t in tables) + '\n')
    print('%s: %d bytes, %d used, %d command tables' % (opt.output, len(img), used, len(tables)))


if __name__ == '__main__':
    sys.exit(main())
