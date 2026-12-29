#include <stdio.h>
#include <stdint.h>
#include <errno.h>
typedef uint32_t u32; struct radeon_device { int x; };
static u32 PLR[64], mc[256]; static int us, busy, lognr; static int locked, self, dllr, bad;
#define RREG32_PLL(r) (PLR[r])
#define RREG32_MC(r) mcr(r)
static u32 mcr(int r) { if (r == 0x77) return 3; return mc[r]; }
static void P(int r, u32 v) { if (r == 4) { u32 d = v ^ PLR[4]; if ((d & 0x1ffc) && !(PLR[4] & 1)) bad++, printf("  BAD: dividers change while running\n"); if ((d & 0x1ffc) && !(PLR[4] & 1<<25)) bad++, printf("  BAD: not bypassed\n");
   if ((d & 1) && !(PLR[4] & 1<<25)) bad++, printf("  BAD: reset while in use\n"); if ((d & (1<<25)) && !(v & 1<<25) && us - locked < 300) bad++, printf("  BAD: used before the lock\n"); if ((d & 1) && !(v & 1)) locked = us; if (!(PLR[6] & 2)) bad++, printf("  BAD: no SW control\n"); }
   PLR[r] = v; if (lognr) printf("  CLK %02x <- %08x at %d us\n", r, v, us); }
static void M(int r, u32 v) { mc[r] = v; if (r == 0x76) { int op = v >> 16 & 7; if (op == 4) self = 1; if (op == 0) self = 0; if (op == 1 && (v & 0x100)) dllr = us; if (op == 1 && (v & 1<<20) && us - dllr < 1) bad++; if ((op == 1 || op == 2) && self) bad++, printf("  BAD: command in self refresh\n"); }
   if (lognr) printf("  MC  %02x <- %08x at %d us\n", r, v, us); }
#define WREG32_PLL(r, v) P(r, v)
#define WREG32_MC(r, v) M(r, v)
#define udelay(x) (us += (x))
static int r520_mc_wait_for_idle(struct radeon_device *r) { return 0; }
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

static void r580_seq_cmd(struct radeon_device *rdev, u32 cmd)
{
	WREG32_MC(R520_MC_SEQ_CMD, cmd);
	udelay(5);
}

static void r580_mpll_set(struct radeon_device *rdev, u32 dividers)
{
	u32 pll = RREG32_PLL(MPLL_FUNC_CNTL), mode = RREG32_PLL(MPLL_CNTL_MODE);
	u32 pwr = RREG32_PLL(MCLK_PWRMGT_CNTL) & ~(MRDCK_SLEEP | MRDCK_RESET | DLL_READY);
	u32 npl0 = RREG32_MC(R520_MC_SEQ_NPL_CTL_I0), npl1 = RREG32_MC(R520_MC_SEQ_NPL_CTL_I1);
	u32 mr = RREG32_MC(R520_MC_PMG_CMD) & 0xffff;

	WREG32_PLL(MCLK_PWRMGT_CNTL, pwr | MRDCK_SLEEP | MRDCK_RESET);
	udelay(10);
	WREG32_PLL(MPLL_CNTL_MODE, mode | MPLL_SW_DIR_CONTROL);
	WREG32_PLL(MPLL_BYPASSCLK_SEL, (RREG32_PLL(MPLL_BYPASSCLK_SEL) & ~0x3f) | MPLL_CLKOUT_BCLK);
	pll |= MPLL_BYPASS_EN;
	WREG32_PLL(MPLL_FUNC_CNTL, pll);
	udelay(5);
	pll |= MPLL_RESET;
	WREG32_PLL(MPLL_FUNC_CNTL, pll);
	udelay(5);
	pll = (pll & ~(MPLL_REF_DIV_MASK | MPLL_FB_DIV_MASK)) | dividers;
	WREG32_PLL(MPLL_FUNC_CNTL, pll);
	udelay(5);
	pll &= ~MPLL_RESET;
	WREG32_PLL(MPLL_FUNC_CNTL, pll);
	udelay(500);				/* there is no bit that says it has locked */
	pll &= ~MPLL_BYPASS_EN;
	WREG32_PLL(MPLL_FUNC_CNTL, pll);
	udelay(10);
	WREG32_PLL(MPLL_CNTL_MODE, mode);

	WREG32_MC(R520_MC_SEQ_NPL_CTL_I0, (npl0 & ~SYC_SEL_MASK) | SYC_SEL_ON);
	WREG32_MC(R520_MC_SEQ_NPL_CTL_I1, (npl1 & ~SYC_SEL_MASK) | SYC_SEL_ON);
	udelay(20);
	WREG32_PLL(MCLK_PWRMGT_CNTL, pwr | MRDCK_RESET);
	udelay(20);
	WREG32_PLL(MCLK_PWRMGT_CNTL, pwr);
	udelay(200);
	WREG32_PLL(MCLK_PWRMGT_CNTL, pwr | DLL_READY);
	udelay(20);
	WREG32_MC(R520_MC_SEQ_NPL_CTL_I0, npl0);
	WREG32_MC(R520_MC_SEQ_NPL_CTL_I1, npl1);
	udelay(5);

	r580_seq_cmd(rdev, MOP_PRECHARGE | GDDR3_PRECHARGE_ALL);
	r580_seq_cmd(rdev, MOP_MODE_REGISTER | mr | GDDR3_DLL_RESET);
	udelay(50);
	r580_seq_cmd(rdev, MOP_PRECHARGE | GDDR3_PRECHARGE_ALL);
	r580_seq_cmd(rdev, MOP_MODE_REGISTER | mr | MC_SEQ_CMD_END);
	udelay(200);
}


int main(void) { struct radeon_device d; int i, n = 0; u32 p0[64], m0[256]; PLR[4] = 0x2500162c; PLR[5] = 1; PLR[0xa] = 0x00010090; mc[0xa] = 0x00073bc0; mc[0xe0] = 0x432;
 __builtin_memcpy(p0, PLR, sizeof PLR); __builtin_memcpy(m0, mc, sizeof mc); printf("%u MHz", r580_mpll_mhz(&d)); r580_mpll_set(&d, R580_MPLL(3, 200)); printf(" -> %u MHz %08x in %d us", r580_mpll_mhz(&d), PLR[4], us);
 r580_mpll_set(&d, p0[4] & (MPLL_REF_DIV_MASK | MPLL_FB_DIV_MASK)); printf(" -> %u MHz %08x\n", r580_mpll_mhz(&d), PLR[4]); mc[0x76] = 0; for (i = 0; i < 64; i++) n += PLR[i] != p0[i]; for (i = 0; i < 256; i++) n += mc[i] != m0[i];
 printf("broken rules %d, registers not as before %d\n", bad, n); return bad || n; }
