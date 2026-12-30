#!/usr/bin/python3 -I
"""motor-regels.py [R520.C]: the engine clock step out of the driver itself, compiled for this PC against a simulated card. In it the chip does reset and lock by itself (AMD's M56 guide, CLKIND 0, 2 and 0x24), and after a new divider the engine stays on the bus clock until the bypass bit goes from 1 to 0 (measured on the G5, 2026-12-29).
It proves that the code keeps to the guide; what the real card does only the G5 can tell."""
import os, re, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../..'); p = sys.argv[1] if len(sys.argv) > 1 else 'build/linux-vlot-7.3.11/drivers/gpu/drm/radeon/r520.c'; s = open(p).read()
deel = s[s.index('#define SPLL_FUNC_CNTL'):s.index('static int radeon_x1950;')]; deel = re.sub(r'^(MODULE_PARM_DESC|module_param_named)\(.*\n', '', deel, flags=re.M)
deel += """
/* only here, to check the outcome: what the engine clock is now */
static u32 r580_spll_mhz(struct radeon_device *rdev) { u32 pll = RREG32_PLL(SPLL_FUNC_CNTL); return 27 * ((pll >> 5 & 0xff) + 1) / ((pll >> 2 & 7) + 1) / 2; }
"""
c = r'''
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
typedef uint32_t u32; struct radeon_device { void *dev; };
static u32 P[64]; static int us, klaar, schr, bad, nooit, bus; static char mel[200];
static void rule(int c, const char *t) { if (c) { bad++; printf("  BAD: %s\n", t); } }
static u32 rd(int r) { return r ? P[r] : (P[0] & ~(1u << 29)) | (us >= klaar ? 1u << 29 : 0); }
static void wr(int r, u32 v) { schr++; rule(r != 0, "another register written"); if (r) { P[r] = v; return; } rule(us < klaar, "written before the chip was ready"); rule((P[0] ^ v) & ~(0x1fe0u | 1u << 25 | 1u << 29), "more than divider and bypass changed"); rule((P[0] ^ v) & 0x1fe0 && !(P[0] >> 25 & 1), "divider changed while the engine runs on it"); if ((P[0] ^ v) & 0x1ffc) bus = 1; if (P[0] >> 25 & 1 && !(v >> 25 & 1)) bus = 0; rule(P[2] & 1, "software in charge");
	klaar = nooit ? 1 << 30 : us + ((P[0] ^ v) & 0x1ffc ? 90 : 1); P[0] = v & ~(1u << 29); }
#define RREG32_PLL(r) rd(r)
#define WREG32_PLL(r, v) wr(r, v)
#define udelay(x) (us += (x))
#define dev_info(d, ...) ((void)(d), snprintf(mel, sizeof mel, __VA_ARGS__))
#define DIV_ROUND_CLOSEST(a, b) (((a) + (b) / 2) / (b))
#define MPLL_FB_DIV_MASK (0xff << 5)
#define MPLL_BYPASS_EN (1 << 25)
''' + deel + r'''
static int f; static void t(const char *n, int mhz, u32 p0, u32 p2, int wacht, int kapot, int wil, int schrijft) { struct radeon_device d = {0}; memset(P, 0, sizeof P); P[0] = p0; P[1] = 1; P[2] = p2; P[3] = 0xd; us = 0; klaar = wacht; schr = bad = bus = 0; nooit = kapot; mel[0] = 0; radeon_x1950_engine = mhz; r580_pmac_sclk(&d);
	int is = bus || (P[0] >> 25 & 1) ? 100 : r580_spll_mhz(&d), ok = !(bad && !kapot) && is >= wil - 2 && is <= wil + 2 && schr == schrijft; f += !ok; printf("%s %-46s %d MHz, %d writes, %d us %s", ok ? "ok  " : "FAIL", n, is, schr, us, mel[0] ? mel : "\n"); }
int main(void) { u32 rom = 0x2100128c; char n[60]; int m[] = {503, 520, 547, 574, 594}; for (int i = 0; i < 5; i++) { snprintf(n, sizeof n, "from the ROM's state to %d", m[i]); t(n, m[i], rom, 0, 0, 0, m[i], 3); }
	t("not asked", 0, rom, 0, 0, 0, 503, 0); t("too high", 625, rom, 0, 0, 0, 503, 0); t("too low", 300, rom, 0, 0, 0, 503, 0); t("already changed (after hibernation)", 574, 0x2100152c, 0, 0, 0, 573, 0); t("on the bypass clock", 574, rom | 1 << 25, 0, 0, 0, 100, 0);
	t("software in charge", 574, rom, 1, 0, 0, 503, 0); t("a change still pending", 574, rom, 0, 500, 0, 503, 0); t("the chip never says it is done", 574, rom, 0, 0, 1, 100, 2); puts(f ? "NOT GOOD" : "ALL GOOD"); return f; }
'''
with tempfile.TemporaryDirectory() as d:
    open(d + '/t.c', 'w').write(c); subprocess.run(['cc', '-O1', '-Wall', '-Wno-unused-function', '-o', d + '/t', d + '/t.c'], check=True); sys.exit(subprocess.run([d + '/t']).returncode)
