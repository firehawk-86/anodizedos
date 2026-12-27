#!/usr/bin/python3 -I
"""rest-schermregs.py: only LOOKS at the display registers of the X1900 on the real G5 (map is read-only, nothing can be written). Run as root there.
Also shows what the kernel itself thinks: 'enabled' = a connector has an encoder, so somebody did a mode set since the last switch-off."""
import mmap, ctypes, struct, glob, time
f = open('/sys/bus/pci/devices/0000:0a:00.0/resource2', 'rb'); m = mmap.mmap(f.fileno(), 0x10000, mmap.MAP_SHARED, mmap.PROT_READ)
rd = lambda r: struct.unpack_from('<I', m, r)[0]
for c in sorted(glob.glob('/sys/class/drm/card*-DVI*')):
    print(c.split('/')[-1], ' '.join('%s=%s' % (n, open(c + '/' + n).read().strip().split('\n')[0]) for n in ('status', 'enabled', 'dpms')))
N = {0x400: 'EXT1_PPLL_REF_DIV_SRC', 0x404: 'EXT1_PPLL_REF_DIV', 0x408: 'EXT1_UPDATE_LOCK', 0x40c: 'EXT1_UPDATE_CNTL', 0x430: 'EXT1_PPLL_FB_DIV', 0x434: 'EXT2_PPLL_FB_DIV', 0x438: 'EXT1_POST_DIV_SRC', 0x43c: 'EXT1_POST_DIV', 0x448: 'EXT1_PPLL_CNTL', 0x44c: 'EXT2_PPLL_CNTL', 0x450: 'P1PLL_CNTL', 0x454: 'P2PLL_CNTL', 0x458: 'P1PLL_INT_SS_CNTL', 0x480: 'PCLK_CRTC1_CNTL', 0x484: 'PCLK_CRTC2_CNTL',
     0x6080: 'D1CRTC_CONTROL', 0x6084: 'D1CRTC_BLANK_CONTROL', 0x609c: 'D1CRTC_STATUS', 0x60a0: 'D1CRTC_STATUS_POSITION', 0x60a4: 'D1CRTC_FRAME_COUNT', 0x60e0: 'D1MODE_MASTER_UPDATE_LOCK', 0x60e8: 'D1CRTC_UPDATE_LOCK', 0x6000: 'D1CRTC_H_TOTAL', 0x6020: 'D1CRTC_V_TOTAL',
     0x6100: 'D1GRPH_ENABLE', 0x6104: 'D1GRPH_CONTROL', 0x6110: 'D1GRPH_PRIMARY', 0x6120: 'D1GRPH_PITCH', 0x6880: 'D2CRTC_CONTROL', 0x68a0: 'D2CRTC_STATUS_POSITION', 0x68a4: 'D2CRTC_FRAME_COUNT', 0x6900: 'D2GRPH_ENABLE',
     0x6144: "D1GRPH_UPDATE (bit 2: a flip is waiting)", 0x6148: "D1GRPH_FLIP_CONTROL", 0x6540: "DxMODE_INT_MASK", 0x7a8c: "LVTMA 7a8c", 0x7b08: "LVTMA_LOAD_DETECT", 0x7afc: "LVTMA 7afc",
     0x7a80: 'LVTMA_CNTL', 0x7a84: 'LVTMA_SOURCE_SELECT', 0x7b00: 'LVTMA_CLOCK_ENABLE', 0x7b04: 'LVTMA_TRANSMITTER_ENABLE', 0x7b10: 'LVTMA_TRANSMITTER_CONTROL', 0x7880: 'TMDSA_CNTL', 0x7884: 'TMDSA_SOURCE_SELECT', 0x7904: 'TMDSA_TRANSMITTER_ENABLE', 0x7910: 'TMDSA_TRANSMITTER_CONTROL', 0x10: 'BIOS_0_SCRATCH', 0x1c: 'BIOS_3_SCRATCH'}
a = {r: rd(r) for r in N}; time.sleep(.3); b = {r: rd(r) for r in N}
for r in sorted(N): print('%04x %-26s %08x%s' % (r, N[r], a[r], '' if a[r] == b[r] else '  -> %08x (moving)' % b[r]))
