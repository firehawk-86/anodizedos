/* SPDX-License-Identifier: MIT */
/* Register model: plain storage, plus the few bits of behaviour that the tables
 * and the driver wait for. Status bits: PLL lock and calibration (rhd_pll.c
 * PLL1Calibrate), CRTC running (guide D1CRTC_CONTROL bit 16), DAC comparators
 * (guide DACA_COMPARATOR_OUTPUT). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "model.h"

uint32_t model_regs[MODEL_REGS];
struct event *model_log;
int model_count, model_src, model_table;
static int log_size;
uint64_t model_time;
unsigned long jiffies;
unsigned char model_mmio[0x10000];
bool model_pll_stuck[2], model_crtc_stuck[2];
unsigned model_dac_load[2];
int model_pll_unlocked_use, model_locked_writes;
static uint64_t pll_ready[2], crtc_stop[2];
static bool pll_cal[2], crtc_run[2];

static void add(int type, uint32_t reg, uint32_t val, uint32_t old)
{
	if (model_count == log_size) {
		log_size = log_size ? log_size * 2 : 4096;
		model_log = realloc(model_log, log_size * sizeof(*model_log));
	}
	model_log[model_count++] = (struct event){ type, model_src, model_table, reg, val, old };
}

uint32_t model_status_bits(uint32_t reg)
{
	switch (reg) {
	case 0x450: case 0x454: return 0x00300000;
	case 0x6080: case 0x6880: return 0x00010000;
	case 0x7860: case 0x7A60: return 0xFFFFFFFF;
	}
	return 0;
}

static void access(void)                       /* one bus access takes 0.1 us */
{
	static int tenth;

	if (++tenth == 10) {
		tenth = 0;
		model_time++;
	}
}

static bool pll_locked(int n)
{
	return pll_cal[n] && !(model_regs[(0x450 + 4 * n) / 4] & 3) && model_time >= pll_ready[n] &&
	       !model_pll_stuck[n];
}

uint32_t model_read(uint32_t reg)
{
	uint32_t v;
	int n;

	if (reg & 3 || reg >= MODEL_REGS * 4) {
		fprintf(stderr, "bad register read %x\n", reg);
		abort();
	}
	access();
	v = model_regs[reg / 4] & ~model_status_bits(reg);
	switch (reg) {
	case 0x450: case 0x454:
		n = (reg - 0x450) / 4;
		if (pll_locked(n))
			v |= 0x00300000;
		break;
	case 0x6080: case 0x6880:
		n = (reg - 0x6080) / 0x800;
		if (crtc_run[n] && !(v & 1) && !model_crtc_stuck[n] && model_time >= crtc_stop[n])
			crtc_run[n] = false;
		if (crtc_run[n])
			v |= 0x00010000;
		break;
	case 0x7860: case 0x7A60:
		n = (reg - 0x7860) / 0x200;
		/* comparators powered, forced data on all three channels */
		if ((model_regs[(reg - 4) / 4] & 0x70000) == 0x70000 && model_regs[(reg - 0x60) / 4] & 1 &&
		    model_regs[(reg - 0x20) / 4] == 0x1E6)
			v = model_dac_load[n];
		break;
	}
	add(EV_READ, reg, v, v);
	return v;
}

void model_write(uint32_t reg, uint32_t val)
{
	uint32_t old;
	int n;

	if (reg & 3 || reg >= MODEL_REGS * 4) {
		fprintf(stderr, "bad register write %x\n", reg);
		abort();
	}
	access();
	old = model_regs[reg / 4];
	add(EV_WRITE, reg, val, old);
	model_regs[reg / 4] = val & ~model_status_bits(reg);
	switch (reg) {
	case 0x450: case 0x454:                 /* leaving reset starts the calibration */
		n = (reg - 0x450) / 4;
		if (val & 3)
			pll_cal[n] = false;
		else if (old & 3) {
			pll_cal[n] = true;
			pll_ready[n] = model_time + 500;
		}
		break;
	case 0x438: case 0x440:
		if ((val & 1) && !pll_locked((reg - 0x438) / 8))
			model_pll_unlocked_use++;
		break;
	case 0x6080: case 0x6880:
		n = (reg - 0x6080) / 0x800;
		if (val & 1)
			crtc_run[n] = true;
		else if (old & 1)               /* 0: at once, else end of line or frame */
			crtc_stop[n] = model_time + ((val >> 8 & 3) ? 16000 : 20);
		break;
	}
	if ((reg & 0xF700) == 0x6000 && (reg & 0xFF) < 0x30 &&
	    ((model_regs[((reg & 0xF800) | 0xE0) / 4] | model_regs[((reg & 0xF800) | 0xE8) / 4]) & 1))
		model_locked_writes++;
}

void model_delay(unsigned int us)
{
	add(EV_DELAY, 0, us, 0);
	model_time += us;
	jiffies = model_time / 1000;
}

void model_clear_log(void)
{
	model_count = 0;
	model_locked_writes = model_pll_unlocked_use = 0;
}

static uint32_t rnd(uint32_t *s)
{
	*s ^= *s << 13; *s ^= *s >> 17; *s ^= *s << 5;
	return *s;
}

void model_reset(uint32_t seed)
{
	int i;

	memset(model_regs, 0, sizeof(model_regs));
	memset(pll_cal, 0, sizeof(pll_cal));
	memset(crtc_run, 0, sizeof(crtc_run));
	memset(model_pll_stuck, 0, sizeof(model_pll_stuck));
	memset(model_crtc_stuck, 0, sizeof(model_crtc_stuck));
	model_dac_load[0] = model_dac_load[1] = 0;
	if (seed) {
		for (i = 0x400 / 4; i < 0x490 / 4; i++)
			model_regs[i] = rnd(&seed);
		for (i = 0x6000 / 4; i < 0x7C00 / 4; i++)
			model_regs[i] = rnd(&seed);
		model_regs[0x10 / 4] = rnd(&seed);
	} else {
		/* reset defaults of the guide, and PLL analog values as a stand-in */
		model_regs[0x448 / 4] = 0x00630034;
		model_regs[0x44C / 4] = 0x00630034;
		model_regs[0x450 / 4] = model_regs[0x454 / 4] = 3;
		for (i = 0; i < 2; i++) {
			int o = i * 0x200 / 4;
			model_regs[0x7854 / 4 + o] = 0x00081000;        /* DAC bandgap 8, white 0x10 */
			model_regs[0x7850 / 4 + o] = 0x01010101;
		}
		model_regs[0x7910 / 4] = 0x10000000;
		model_regs[0x7B10 / 4] = 0x10000000;
	}
	model_sync();
	model_clear_log();
}

/* the hidden state that belongs to the register contents */
void model_sync(void)
{
	int i;

	for (i = 0; i < 2; i++) {
		model_regs[(0x450 + 4 * i) / 4] &= ~0x300000;
		model_regs[(0x6080 + 0x800 * i) / 4] &= ~0x10000;
		crtc_run[i] = model_regs[(0x6080 + 0x800 * i) / 4] & 1;
		pll_cal[i] = !(model_regs[(0x450 + 4 * i) / 4] & 3);
		pll_ready[i] = crtc_stop[i] = 0;
	}
}
