/* OLD, with the arbiter ratio that is no longer in the driver (it hung the card); motor-regels.py tests the driver of now. The engine clock step and the ratio of r520.c against a simulated card that watches the rules of the PLL. */
#include <stdio.h>
#include <stdint.h>
typedef uint32_t u32; struct radeon_device { void *dev; };
static u32 PLR[64], mc[256]; static int us, locked, bad;
static void rule(int c, const char *t) { if (c) { bad++; printf("  BAD: %s\n", t); } }
static void P(int r, u32 v) { if (r == 0) { u32 o = PLR[0], d = o ^ v; rule((d & 0x1ffc) && !(o & 1), "divider changes while running"); rule((d & 1) && !(o & 1 << 25), "reset while in use");
	rule((d & 1 << 25) && !(v & 1 << 25) && (us - locked < 300 || (v & 1)), "used before the lock"); rule((d & 1 << 25) && (v & 1 << 25) && (PLR[1] & 0x3f) != 1, "bypass to a clock that is not chosen");
	rule(!(PLR[2] & 1), "not under control of the software"); rule(d & 0x1ffffe & ~0x1fe0, "something else changes"); if ((d & 1) && !(v & 1)) locked = us; } PLR[r] = v; }
#define RREG32_PLL(r) (PLR[r])
#define WREG32_PLL(r, v) P(r, v)
#define RREG32_MC(r) (mc[r])
#define WREG32_MC(r, v) (mc[r] = (v))
#define udelay(x) (us += (x))
#define dev_info(d, ...) ((void)(d), printf("  " __VA_ARGS__))
#define MPLL_FUNC_CNTL			0x04		/* CLKIND */
#define   MPLL_RESET			(1 << 0)
#define   MPLL_REF_DIV_MASK		(7 << 2)
#define   MPLL_FB_DIV_MASK		(0xff << 5)
#define   MPLL_BYPASS_EN		(1 << 25)
#define MPLL_BYPASSCLK_SEL		0x05
#define   MPLL_CLKOUT_BCLK		1
#define MPLL_CNTL_MODE			0x06
#define   MPLL_SW_DIR_CONTROL		(1 << 1)
#define MCLK_PWRMGT_CNTL		0x0a
#define   DLL_READY			(1 << 4)
#define   MRDCK_SLEEP			(0xf << 8)
#define   MRDCK_RESET			(0xf << 12)
#define R520_MC_SEQ_NPL_CTL_I0		0x6a		/* MCIND */
#define R520_MC_SEQ_NPL_CTL_I1		0x6b
#define   SYC_SEL_MASK			(3 << 4)
#define   SYC_SEL_ON			(1 << 4)
#define R520_MC_SEQ_CMD			0x76
#define   MOP_MODE_REGISTER		(1 << 16)
#define   MOP_PRECHARGE			(2 << 16)
#define   MC_SEQ_CMD_END		(1 << 20)
#define R520_MC_PMG_CMD			0xe0
#define   GDDR3_PRECHARGE_ALL		(1 << 8)
#define   GDDR3_DLL_RESET		(1 << 8)

#define R580_MPLL(ref, fb)	(((ref) - 1) << 2 | ((fb) - 1) << 5)	/* 27 MHz x fb / ref / 2 */

static u32 r580_mpll_mhz(struct radeon_device *rdev)
{
	u32 pll = RREG32_PLL(MPLL_FUNC_CNTL);

	return 27 * ((pll >> 5 & 0xff) + 1) / ((pll >> 2 & 7) + 1) / 2;
}

#define SPLL_FUNC_CNTL			0x00		/* CLKIND, the bits as in MPLL_FUNC_CNTL */
#define SPLL_BYPASSCLK_SEL		0x01
#define   SPLL_CLKOUT_BCLK		1
#define SPLL_CNTL_MODE			0x02
#define   SPLL_SW_DIR_CONTROL		(1 << 0)

static u32 r580_spll_mhz(struct radeon_device *rdev)
{
	u32 pll = RREG32_PLL(SPLL_FUNC_CNTL);

	return 27 * ((pll >> 5 & 0xff) + 1) / ((pll >> 2 & 7) + 1) / 2;
}

/* The engine clock, before anything draws: on the bus clock, PLL in reset, the new divider, lock, back. */
static void r580_spll_set(struct radeon_device *rdev, u32 fb)
{
	u32 pll = RREG32_PLL(SPLL_FUNC_CNTL), mode = RREG32_PLL(SPLL_CNTL_MODE);

	WREG32_PLL(SPLL_CNTL_MODE, mode | SPLL_SW_DIR_CONTROL);
	WREG32_PLL(SPLL_BYPASSCLK_SEL, (RREG32_PLL(SPLL_BYPASSCLK_SEL) & ~0x3f) | SPLL_CLKOUT_BCLK);
	pll |= MPLL_BYPASS_EN;
	WREG32_PLL(SPLL_FUNC_CNTL, pll);
	udelay(5);
	pll |= MPLL_RESET;
	WREG32_PLL(SPLL_FUNC_CNTL, pll);
	udelay(5);
	pll = (pll & ~MPLL_FB_DIV_MASK) | (fb - 1) << 5;
	WREG32_PLL(SPLL_FUNC_CNTL, pll);
	udelay(5);
	pll &= ~MPLL_RESET;
	WREG32_PLL(SPLL_FUNC_CNTL, pll);
	udelay(500);
	pll &= ~MPLL_BYPASS_EN;
	WREG32_PLL(SPLL_FUNC_CNTL, pll);
	udelay(10);
	WREG32_PLL(SPLL_CNTL_MODE, mode);
}

#define R520_MC_ARB_DRAM_PENALTIES3	0x15
#define   MC_RATIO_CLK_MODE_MASK	(3 << 8)
#define R520_MC_ARB_RATIO_CLK_SEQ	0x16

/*
 * The arbiter has to know how much faster the memory runs than the engine: the whole part
 * in MC_RATIO_CLK_MODE (0: up to 1, 1: up to 2, ...), the rest as that share of 32 bits,
 * evenly spread. The ROM leaves 0 here, although its own 600 and 500 MHz are 1.2.
 */
static void r580_arb_ratio(struct radeon_device *rdev)
{
	u32 sclk = r580_spll_mhz(rdev), mclk = r580_mpll_mhz(rdev), mode, ones, sum = 0, seq = 0;
	int i;

	if (!sclk || mclk <= sclk || mclk > 4 * sclk)
		return;
	mode = (mclk - 1) / sclk;
	ones = (mclk - mode * sclk) * 32 / sclk;
	for (i = 31; i >= 0; i--) {
		sum += ones;
		if (sum >= 32) {
			sum -= 32;
			seq |= 1u << i;
		}
	}
	WREG32_MC(R520_MC_ARB_DRAM_PENALTIES3, (RREG32_MC(R520_MC_ARB_DRAM_PENALTIES3) & ~MC_RATIO_CLK_MODE_MASK) | mode << 8);
	WREG32_MC(R520_MC_ARB_RATIO_CLK_SEQ, seq);
	dev_info(rdev->dev, "x1950: engine %u, memory %u MHz: ratio mode %u, %u of 32 (%08x)\n", sclk, mclk, mode, ones, seq);
}


int main(void) { static const int M[] = {503, 520, 547, 574, 594}; struct radeon_device d = {0}; int i, k, fout = 0; for (i = 0; i < 5; i++) { u32 p0[64], fb = (M[i] * 8 + 13) / 27;
	PLR[0] = 0x2100128c; PLR[1] = 6; PLR[2] = 0; PLR[4] = 0x250018e8; mc[0x15] = 0x23; mc[0x16] = 0xffff7fff; __builtin_memcpy(p0, PLR, sizeof PLR); us = 0; r580_spll_set(&d, fb);
	printf("%d asked: %u MHz %08x in %d us\n", M[i], r580_spll_mhz(&d), PLR[0], us); r580_arb_ratio(&d); rule((int)r580_spll_mhz(&d) - M[i] > 2 || M[i] - (int)r580_spll_mhz(&d) > 2, "another clock than asked"); rule(mc[0x15] != 0x123, "ratio mode");
	for (k = 3; k < 64; k++) fout += PLR[k] != p0[k]; fout += PLR[2] != p0[2]; } printf("broken rules %d, other registers changed %d\n", bad, fout); return bad || fout; }
