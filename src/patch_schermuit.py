#!/usr/bin/env python3
"""patch_schermuit.py DIR: radeon (R5xx: X1300-X1950), no picture after the screen was switched off. DIR = .../drivers/gpu/drm/radeon

1. The cause. X's standby (and its screen saver blanking) takes the CRTC down completely. The kernel then calls the SetPixelClock
   table with clock 0, which puts the pixel PLL in reset + power down (P1PLL_CNTL 0x450, bits 0-1) but leaves its dividers.
   When the screen comes back the same mode is set again. The table (v1.2) first compares the wanted dividers with those in the
   registers and returns at once when they are equal: the PLL is never started, so no pixel clock, no vblank, no page flips.
   Fix: when the PLL is found in reset, run the table first with a neighbouring feedback divider, so it takes the full road.
2. The hang. Without vblank radeon_flip_work_func waits for ever for the end of a vertical blank that stands still, and X waits
   for ever for the page flip event. Fix: that wait lasts 100 ms at most, and a watchdog looks every 250 ms at a flip that is not
   reported done: it finishes the flip after two looks with the crtc on, or after 3 s with the crtc off (a mode change that is
   going on must not count), with one line in the kernel log. In normal use it is only moved ahead at every flip."""
import sys, os
f = os.path.join(sys.argv[1], 'atombios_crtc.c'); s = open(f).read()
if 'atombios_crtc_wake_pll' in s: print('already patched'); sys.exit()
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
one('static void atombios_crtc_set_pll(struct drm_crtc *crtc, struct drm_display_mode *mode)\n{\n', '''/*
 * The SetPixelClock table of R5xx boards does nothing when the requested
 * dividers are already in the PLL registers. That is still the case after
 * the PLL was disabled by atombios_crtc_disable(): only the reset and power
 * down bits are set then, and setting the same mode again leaves the crtc
 * without a pixel clock. Make sure that the table sees a difference.
 */
static bool atombios_crtc_pll_is_down(struct radeon_device *rdev, int pll_id)
{
	if (!ASIC_IS_AVIVO(rdev) || ASIC_IS_DCE3(rdev))
		return false;

	switch (pll_id) {
	case ATOM_PPLL1:
		return RREG32(AVIVO_P1PLL_CNTL) & AVIVO_PPLL_RESET_PDN;
	case ATOM_PPLL2:
		return RREG32(AVIVO_P2PLL_CNTL) & AVIVO_PPLL_RESET_PDN;
	default:
		return false;
	}
}

static void atombios_crtc_wake_pll(struct drm_crtc *crtc, int pll_id,
				   u32 encoder_mode, u32 encoder_id, u32 clock,
				   u32 ref_div, u32 fb_div, u32 frac_fb_div,
				   u32 post_div, int bpc, struct radeon_atom_ss *ss)
{
	struct radeon_crtc *radeon_crtc = to_radeon_crtc(crtc);
	struct radeon_device *rdev = crtc->dev->dev_private;

	if (!atombios_crtc_pll_is_down(rdev, pll_id))
		return;

	atombios_crtc_program_pll(crtc, radeon_crtc->crtc_id, pll_id,
				  encoder_mode, encoder_id, clock,
				  ref_div, fb_div ^ 1, frac_fb_div, post_div,
				  bpc, false, ss);
	drm_dbg_kms(crtc->dev, "[CRTC:%d:%s] PPLL%d was down, started again\\n",
		    crtc->base.id, crtc->name, pll_id + 1);
}

static void atombios_crtc_set_pll(struct drm_crtc *crtc, struct drm_display_mode *mode)
{
''')
one('''				 radeon_crtc->crtc_id, &radeon_crtc->ss);

	atombios_crtc_program_pll(crtc, radeon_crtc->crtc_id, radeon_crtc->pll_id,
''', '''				 radeon_crtc->crtc_id, &radeon_crtc->ss);

	atombios_crtc_wake_pll(crtc, radeon_crtc->pll_id, encoder_mode,
			       radeon_encoder->encoder_id, clock, ref_div,
			       fb_div, frac_fb_div, post_div, radeon_crtc->bpc,
			       &radeon_crtc->ss);
	atombios_crtc_program_pll(crtc, radeon_crtc->crtc_id, radeon_crtc->pll_id,
''')
open(f, 'w').write(s)
f = os.path.join(sys.argv[1], 'r500_reg.h'); s = open(f).read()
one('''#define AVIVO_P2PLL_CNTL                                        0x454
''', '''#define AVIVO_P2PLL_CNTL                                        0x454
#	define AVIVO_PPLL_RESET_PDN                             0x3
''')
open(f, 'w').write(s)

f = os.path.join(sys.argv[1], 'radeon_mode.h'); s = open(f).read()
one("""	enum radeon_flip_status flip_status;
""", """	enum radeon_flip_status flip_status;
	struct delayed_work flip_watchdog;
	unsigned int flip_strikes;
""")
open(f, 'w').write(s)

f = os.path.join(sys.argv[1], 'radeon_display.c'); s = open(f).read()
one("""	drm_crtc_cleanup(crtc);
	destroy_workqueue(radeon_crtc->flip_queue);
""", """	drm_crtc_cleanup(crtc);
	cancel_delayed_work_sync(&radeon_crtc->flip_watchdog);
	destroy_workqueue(radeon_crtc->flip_queue);
""")
one("""/**
 * radeon_flip_work_func - page flip framebuffer
""", """#define RADEON_FLIP_TIMEOUT	(HZ / 4)

/*
 * Page flips are reported as done from the vblank interrupt. When the crtc has
 * no pixel clock that never happens, and userspace would wait for ever for the
 * event. Finish the flip here in that case.
 */
static void radeon_flip_watchdog_func(struct work_struct *__work)
{
	struct radeon_crtc *radeon_crtc =
		container_of(to_delayed_work(__work), struct radeon_crtc, flip_watchdog);
	struct drm_device *dev = radeon_crtc->base.dev;
	unsigned long flags;
	bool stuck;

	spin_lock_irqsave(&dev->event_lock, flags);
	if (radeon_crtc->flip_status != RADEON_FLIP_SUBMITTED) {
		spin_unlock_irqrestore(&dev->event_lock, flags);
		return;
	}
	/* two looks with the crtc on, or twelve with it off: a mode set may be going on */
	radeon_crtc->flip_strikes += radeon_crtc->enabled ? 6 : 1;
	stuck = radeon_crtc->flip_strikes >= 12;
	spin_unlock_irqrestore(&dev->event_lock, flags);
	if (!stuck) {
		queue_delayed_work(system_percpu_wq, &radeon_crtc->flip_watchdog,
				   RADEON_FLIP_TIMEOUT);
		return;
	}

	drm_warn_once(dev, "[CRTC:%d:%s] page flip without vblank, is the pixel clock running?\\n",
		      radeon_crtc->base.base.id, radeon_crtc->base.name);
	radeon_crtc_handle_flip(dev->dev_private, radeon_crtc->crtc_id);
}

/**
 * radeon_flip_work_func - page flip framebuffer
""")
one("""	struct drm_crtc *crtc = &radeon_crtc->base;
	unsigned long flags;
	int r;
	int vpos, hpos;
""", """	struct drm_crtc *crtc = &radeon_crtc->base;
	unsigned long flags, timeout;
	int r;
	int vpos, hpos;
""")
one("""	while (radeon_crtc->enabled &&
		(radeon_get_crtc_scanoutpos(dev, work->crtc_id, 0,
""", """	timeout = jiffies + HZ / 10;
	while (radeon_crtc->enabled && time_before(jiffies, timeout) &&
		(radeon_get_crtc_scanoutpos(dev, work->crtc_id, 0,
""")
one("""	radeon_crtc->flip_status = RADEON_FLIP_SUBMITTED;
	spin_unlock_irqrestore(&crtc->dev->event_lock, flags);
""", """	radeon_crtc->flip_status = RADEON_FLIP_SUBMITTED;
	radeon_crtc->flip_strikes = 0;
	spin_unlock_irqrestore(&crtc->dev->event_lock, flags);
	mod_delayed_work(system_percpu_wq, &radeon_crtc->flip_watchdog, RADEON_FLIP_TIMEOUT);
""")
one("""	radeon_crtc->flip_queue = alloc_workqueue("radeon-crtc",
""", """	INIT_DELAYED_WORK(&radeon_crtc->flip_watchdog, radeon_flip_watchdog_func);
	radeon_crtc->flip_queue = alloc_workqueue("radeon-crtc",
""")
open(f, 'w').write(s); print('patched')
