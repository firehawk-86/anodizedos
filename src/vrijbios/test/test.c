/* SPDX-License-Identifier: MIT */
/* Compares our ATOM tables, run by the kernel's own atom.c and called by the
 * kernel's own mode setting code, with what radeonhd's own C code writes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "model.h"

/* table numbers, checked against the kernel header by run.py */
enum { T_PIXCLK = 12, T_LOAD = 21, T_LVTMA_ENC = 22, T_DAC1_ENC = 24, T_DAC2_ENC = 25, T_TMDSA_ENC = 30,
       T_SCALER = 33, T_BLANK = 34, T_ENABLE = 35, T_TIMING = 39, T_OVERSCAN = 40, T_SOURCE = 42, T_LOCK = 44,
       T_DTD = 49, T_LVTMA_OUT = 51, T_TMDSA_OUT = 66, T_DAC1_OUT = 68, T_DAC2_OUT = 69 };

/* CVT reduced blanking, VESA DMT and CEA-861 timings */
static const struct tmode modes[] = {
	{ "1920x1200RB", 154000, 1920, 1968, 2000, 2080, 1200, 1203, 1209, 1235, false, true },
	{ "1920x1080",   148500, 1920, 2008, 2052, 2200, 1080, 1084, 1089, 1125, false, false },
	{ "1280x1024",   108000, 1280, 1328, 1440, 1688, 1024, 1025, 1028, 1066, false, false },
	{ "1024x768",     65000, 1024, 1048, 1184, 1344,  768,  771,  777,  806, true, true },
	{ "640x480",      25175,  640,  656,  752,  800,  480,  490,  492,  525, true, true },
	{ "2560x1600RB", 268500, 2560, 2608, 2640, 2720, 1600, 1603, 1609, 1646, false, true },
	{ "1920x1080i",   74250, 1920, 2008, 2052, 2200, 1080, 1084, 1094, 1125, false, false, true },
};
#define NMODES ((int)(sizeof(modes) / sizeof(modes[0])))
static const struct { int device, out; const char *name; bool tmds; } outs[4] = {
	{ 9, R_LVTMA, "DFP3/LVTMA", true }, { 3, R_TMDSA, "DFP1/TMDSA", true },
	{ 0, R_DACA, "CRT1/DAC A", false }, { 4, R_DACB, "CRT2/DAC B", false } };

static int fails, checks, coherent;
static uint32_t snap[MODEL_REGS], state_a[MODEL_REGS];
static struct event *log_a;
static int count_a;

#define CHECK(c, ...) do { checks++; if (!(c)) { if (fails++ < 25) { printf("    FAIL "); printf(__VA_ARGS__); printf("\n"); } } } while (0)

static uint32_t rd(uint32_t reg) { return model_regs[reg / 4]; }

/* ---------------------------------------------------------- allowed registers */
static bool allowed(uint32_t r)
{
	static const uint32_t crtc[] = { 0x6000, 0x6004, 0x6008, 0x600C, 0x6020, 0x6024, 0x6028, 0x602C, 0x6080, 0x6084,
		0x6088, 0x6098, 0x60B4, 0x60E0, 0x60E8, 0x6144, 0x6588, 0x658C, 0x6590, 0x6594, 0x659C, 0x65A4, 0x65B0,
		0x65C0, 0x65CC, 0x65D4, 0x65D8 };
	static const uint32_t dac[] = { 0x7800, 0x7804, 0x7820, 0x7824, 0x7828, 0x7838, 0x783C, 0x7840, 0x7850, 0x7854,
		0x7858, 0x785C };
	static const uint32_t other[] = { 0x0010, 0x480, 0x484, 0x7880, 0x7884, 0x7888, 0x788C, 0x7894, 0x78D0, 0x78D8,
		0x7904, 0x790C, 0x7910, 0x7A80, 0x7A84, 0x7A88, 0x7A8C, 0x7A94, 0x7AD0, 0x7AD8, 0x7B00, 0x7B04, 0x7B0C,
		0x7B10, 0x7B14 };
	static const uint32_t pll[] = { 0x400, 0x404, 0x408, 0x40C, 0x410, 0x414, 0x418, 0x41C, 0x430, 0x434, 0x438, 0x43C,
		0x440, 0x444, 0x448, 0x44C, 0x450, 0x454, 0x458, 0x45C };
	unsigned i;

	for (i = 0; i < sizeof(crtc) / 4; i++)
		if (r == crtc[i] || r == crtc[i] + 0x800)
			return true;
	for (i = 0; i < sizeof(dac) / 4; i++)
		if (r == dac[i] || r == dac[i] + 0x200)
			return true;
	for (i = 0; i < sizeof(other) / 4; i++)
		if (r == other[i])
			return true;
	for (i = 0; i < sizeof(pll) / 4; i++)
		if (r == pll[i])
			return true;
	return false;
}

static bool touched[MODEL_REGS];

static void check_registers(void)
{
	int i;

	for (i = 0; i < model_count; i++)
		if (model_log[i].src == SRC_ATOM && model_log[i].type == EV_WRITE) {
			touched[model_log[i].reg / 4] = true;
			CHECK(allowed(model_log[i].reg), "table %s wrote register %04X", k_table_name(model_log[i].table), model_log[i].reg);
		}
}

/* ---------------------------------------------------------- step comparison */
static void side_a(void)                        /* remember our run, go back to the start state */
{
	check_registers();
	log_a = realloc(log_a, (model_count + 1) * sizeof(*log_a));
	memcpy(log_a, model_log, model_count * sizeof(*log_a));
	count_a = model_count;
	memcpy(state_a, model_regs, sizeof(state_a));
}

static bool skip(const struct event *e, const uint32_t *except, bool delays)
{
	int i;

	if (e->type == EV_READ || (e->type == EV_DELAY && !delays))
		return true;
	for (i = 0; except && except[i]; i++)
		if (e->type == EV_WRITE && (e->reg == except[i] || e->reg == except[i] + 0x800))
			return true;
	return false;
}

/* the same value written twice in a row counts once (radeonhd does that in the DAC code) */
static bool repeat(const struct event *log, int i)
{
	const struct event *e = &log[i];

	if (e->type != EV_WRITE)
		return false;
	while (--i >= 0 && log[i].type == EV_READ)
		;
	return i >= 0 && log[i].type == EV_WRITE && log[i].reg == e->reg && log[i].val == e->val;
}

/* same writes with the same values in the same order (and the same delays) */
static void same_steps(const char *what, const uint32_t *except, bool delays)
{
	int a = 0, b = 0;

	for (;;) {
		while (a < count_a && (skip(&log_a[a], except, delays) || repeat(log_a, a)))
			a++;
		while (b < model_count && (skip(&model_log[b], except, delays) || repeat(model_log, b)))
			b++;
		if (a == count_a || b == model_count)
			break;
		if (log_a[a].type != model_log[b].type || log_a[a].reg != model_log[b].reg || log_a[a].val != model_log[b].val)
			break;
		a++;
		b++;
	}
	CHECK(a == count_a && b == model_count, "%s: ours %s %04X=%08X, radeonhd %s %04X=%08X", what,
	      a == count_a ? "end" : log_a[a].type == EV_DELAY ? "delay" : "write", a == count_a ? 0 : log_a[a].reg, a == count_a ? 0 : log_a[a].val,
	      b == model_count ? "end" : model_log[b].type == EV_DELAY ? "delay" : "write", b == model_count ? 0 : model_log[b].reg, b == model_count ? 0 : model_log[b].val);
}

static uint32_t start_seed;
static bool stuck_pll;
static void start(uint32_t seed) { start_seed = seed; model_reset(seed); model_pll_stuck[0] = model_pll_stuck[1] = stuck_pll; }
static void again(void) { side_a(); start(start_seed); }

static void ps(int table, int n, uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f)
{
	uint32_t p[8] = { a, b, c, d, e, f };

	CHECK(k_exec_words(table, p, n) == 0, "table %s failed", k_table_name(table));
}

static uint32_t misc(const struct tmode *m)     /* ATOM_MODE_MISC_INFO */
{
	return (m->nhsync ? 2 : 0) | (m->nvsync ? 4 : 0) | (m->interlace ? 0x80 : 0);
}

static void steps(uint32_t seed)
{
	static const uint32_t grph[] = { 0x6100, 0 }, src[] = { 0x7884, 0x7A84, 0x7804, 0x7A04, 0x7A94, 0 };
	/* 7A94 (LVTMA dither): radeonhd's bit 26 gets lost in a CARD16, so it never resets the dither unit; the guide has the bit */
	/* polarity: guide instead of radeonhd; 6528 is written by the kernel itself */
	static const uint32_t pol[] = { 0x600C, 0x602C, 0x6528, 0x6088, 0 };
	/* viewport: written by the kernel itself */
	static const uint32_t view[] = { 0x6580, 0x6584, 0 };
	/* radeonhd does not put these back, we do; scratch is only ours */
	static const uint32_t sense[] = { 0x0010, 0 };
	int c, i, o;

	for (c = 0; c < 2; c++) {
		start(seed); ps(T_ENABLE, 1, c | 0x100, 0, 0, 0, 0, 0); again(); r_crtc_power(c, true);
		same_steps("CRTC on", grph, false);
		start(seed); ps(T_ENABLE, 1, c, 0, 0, 0, 0, 0); again(); r_crtc_power(c, false);
		same_steps("CRTC off", grph, false);
		start(seed); ps(T_BLANK, 2, c | 0x100, 0, 0, 0, 0, 0); again(); r_crtc_blank(c, true);
		same_steps("blank", NULL, true);
		start(seed); ps(T_BLANK, 2, c, 0, 0, 0, 0, 0); again(); r_crtc_blank(c, false);
		same_steps("unblank", NULL, true);
		for (i = 0; i < NMODES; i++) {
			const struct tmode *m = &modes[i];
			struct divs d = { 2 + i % 6, 60 + 13 * i, 2 + i, true };

			start(seed);
			ps(T_DTD, 6, m->hd | (m->ht - m->hd) << 16, m->vd | (m->vt - m->vd) << 16, (m->hss - m->hd) | (m->hse - m->hss) << 16,
			   (m->vss - m->vd) | (m->vse - m->vss) << 16, misc(m), c);
			CHECK((rd(0x600C + 0x800 * c) & 1) == m->nhsync && (rd(0x602C + 0x800 * c) & 1) == m->nvsync, "sync polarity %s", m->name);
			again(); r_crtc_mode(c, m);
			same_steps("DTD timing", pol, true);
			/* written in another place of the sequence, same value */
			CHECK(state_a[(0x6088 + 0x800 * c) / 4] == rd(0x6088 + 0x800 * c), "interlace %s", m->name);
			start(seed);
			ps(T_TIMING, 6, m->ht | m->hd << 16, m->hss | (m->hse - m->hss) << 16, m->vt | m->vd << 16, m->vss | (m->vse - m->vss) << 16,
			   misc(m) | c << 16, 0);
			again(); r_crtc_mode(c, m);
			same_steps("absolute timing", pol, true);
			CHECK(state_a[(0x6088 + 0x800 * c) / 4] == rd(0x6088 + 0x800 * c), "interlace %s", m->name);
			start(seed); ps(T_PIXCLK, 3, m->clock / 10 | d.ref << 16, d.fb | d.post << 16, c | c << 16, 0, 0, 0);
			again(); r_pll_set(c, &d, m->clock);
			same_steps("PLL set", NULL, false);
		}
		start(seed); ps(T_PIXCLK, 3, 0, 0, c | c << 16, 0, 0, 0); again(); r_pll_power(c, false);
		same_steps("PLL off", NULL, true);
		start(seed); ps(T_OVERSCAN, 3, 0, 0, c, 0, 0, 0); ps(T_SCALER, 1, c, 0, 0, 0, 0, 0);
		again(); r_crtc_scale(c, &modes[0], NULL, 0);
		same_steps("scaler off", view, true);
		start(seed); ps(T_OVERSCAN, 3, 320 | 320 << 16, 88 | 88 << 16, c, 0, 0, 0); ps(T_SCALER, 1, c | 0x100, 0, 0, 0, 0, 0);
		again(); r_crtc_scale(c, &modes[2], &modes[0], 2);
		same_steps("scaler center", view, true);
		start(seed); ps(T_OVERSCAN, 3, 0, 0, c, 0, 0, 0); ps(T_SCALER, 1, c | 0x200, 0, 0, 0, 0, 0);
		again(); r_crtc_scale(c, &modes[2], &modes[0], 1);
		same_steps("scaler full", view, true);
	}
	for (o = 0; o < 4; o++) {
		static const int enc[] = { T_LVTMA_ENC, T_TMDSA_ENC, T_DAC1_ENC, T_DAC2_ENC };
		static const int outp[] = { T_LVTMA_OUT, T_TMDSA_OUT, T_DAC1_OUT, T_DAC2_OUT };

		for (i = 0; i < NMODES * 2; i++) {
			const struct tmode *m = &modes[i / 2];
			bool dual = m->clock > 165000;

			c = i & 1;
			if (outs[o].tmds)
				r_out_coherent(outs[o].out, coherent);
			start(seed);
			ps(T_SOURCE, 1, c | outs[o].device << 8, 0, 0, 0, 0, 0);
			if (outs[o].tmds)
				ps(enc[o], 2, m->clock / 10 | (dual ? 1 : 0) << 16 | (coherent ? 2 : 0) << 16 | 1 << 24, 0, 0, 0, 0, 0);
			else
				ps(enc[o], 1, m->clock / 10 | 1 << 16 | 1 << 24, 0, 0, 0, 0, 0);
			again(); r_out_mode(outs[o].out, c, m);
			same_steps(outs[o].name, src, true);
			CHECK(state_a[(outs[o].tmds ? o ? 0x7884 : 0x7A84 : o == 2 ? 0x7804 : 0x7A04) / 4] ==
			      rd(outs[o].tmds ? o ? 0x7884 : 0x7A84 : o == 2 ? 0x7804 : 0x7A04), "%s source select", outs[o].name);
			if (o == 0)
				CHECK(state_a[0x7A94 / 4] == (rd(0x7A94) & ~0x04000000), "LVTMA dither %08X %08X", state_a[0x7A94 / 4], rd(0x7A94));
			/* output on after the encoder was set, then off */
			r_out_power(outs[o].out, false);
			start(seed);
			if (outs[o].tmds)
				model_regs[(o ? 0x7880 : 0x7A80) / 4] = (model_regs[(o ? 0x7880 : 0x7A80) / 4] & ~0x01000000) | (dual ? 0x01000000 : 0);
			memcpy(snap, model_regs, sizeof(snap));
			ps(outp[o], 1, 1, 0, 0, 0, 0, 0);
			again(); memcpy(model_regs, snap, sizeof(snap));
			r_out_power(outs[o].out, true);
			same_steps(outs[o].name, NULL, true);
			start(seed); ps(outp[o], 1, 0, 0, 0, 0, 0, 0); again(); r_out_power(outs[o].out, false);
			same_steps(outs[o].name, NULL, true);
		}
	}
	for (o = 2; o < 4; o++)
		for (i = 0; i < 8; i++) {
			uint32_t scratch, bits = o == 2 ? 0x3 : 0x300;
			int base = o == 2 ? 0x7800 : 0x7A00, j;

			start(seed); model_dac_load[o - 2] = i << 1;
			memcpy(snap, model_regs, sizeof(snap));
			ps(T_LOAD, 3, (o == 2 ? 1 : 0x10) | (o - 2) << 16, 0, 0, 0, 0, 0);
			scratch = rd(0x10);
			CHECK((scratch & bits) == (i == 7 ? bits & 0x202 : 0) && !((scratch ^ snap[4]) & ~bits), "load %d answer %08X", i, scratch);
			for (j = 0; j < 0x64; j += 4)
				CHECK(j == 0x38 || rd(base + j) == snap[(base + j) / 4], "%s register %04X not restored", outs[o].name, base + j);
			again(); model_dac_load[o - 2] = i << 1;
			CHECK(r_out_sense(outs[o].out) == (i == 7), "radeonhd sense");
			/* identical up to the answer; what is put back was checked above */
			while (count_a && log_a[count_a - 1].type != EV_DELAY)
				count_a--;
			while (model_count && model_log[model_count - 1].type != EV_DELAY)
				model_count--;
			same_steps("load detection", sense, true);
		}
}

/* tables without a radeonhd function to compare with: exact effect, nothing else */
struct effect { uint32_t reg, clear, set; };
static void effect(const char *what, const struct effect *e)
{
	int i, j;

	for (i = 0; i < MODEL_REGS; i++) {
		uint32_t want = snap[i];

		for (j = 0; e[j].reg; j++)
			if (e[j].reg == i * 4u)
				want = (want & ~e[j].clear) | e[j].set;
		CHECK(model_regs[i] == want, "%s: %04X is %08X, expected %08X", what, i * 4, model_regs[i], want);
	}
	check_registers();
}

static void effects(uint32_t seed)
{
	const struct tmode *m = &modes[0];
	uint32_t o, p[8];
	int c, i;

	for (c = 0; c < 2; c++) {
		o = 0x800 * c;
		for (i = 0; i < 2; i++) {
			start(seed); memcpy(snap, model_regs, sizeof(snap));
			ps(T_LOCK, 1, c | i << 8, 0, 0, 0, 0, 0);
			effect("lock table", (struct effect[]){ { 0x60E0 + o, 1 }, { 0x60E8 + o, 1 }, { 0x6144 + o, 0x10000 }, { 0 } });
			start(seed); memcpy(snap, model_regs, sizeof(snap));
			ps(6, 1, c | i << 8, 0, 0, 0, 0, 0);
			effect("read request table", (struct effect[]){ { 0x6080 + o, 0x01000000, i ? 0 : 0x01000000 }, { 0 } });
		}
		for (i = 0; i < 512; i++) {             /* every combination of sync and interlace flags */
			start(seed);
			ps(T_DTD, 6, m->hd | (m->ht - m->hd) << 16, m->vd | (m->vt - m->vd) << 16, (m->hss - m->hd) | (m->hse - m->hss) << 16,
			   (m->vss - m->vd) | (m->vse - m->vss) << 16, i | 0x03050000, c);
			CHECK(rd(0x600C + o) == ((i >> 1 & 1) | (i & 0x40 ? 0x10000 : 0)) && rd(0x602C + o) == (i >> 2 & 1) &&
			      rd(0x6088 + o) == (i >> 7 & 1), "mode flags %03X", i);
			/* borders 5 and 3: blanking gets shorter on both sides */
			CHECK(rd(0x6004 + o) == ((m->ht - m->hss - 5) << 16 | (m->ht - m->hss + m->hd + 5)) &&
			      rd(0x6024 + o) == ((m->vt - m->vss - 3) << 16 | (m->vt - m->vss + m->vd + 3)), "border");
		}
	}
	start(seed); memcpy(snap, model_regs, sizeof(snap));
	ps(T_TMDSA_ENC, 2, 0x00031234, 0, 0, 0, 0, 0);
	effect("TMDSA encoder off", (struct effect[]){ { 0x7880, 1 }, { 0 } });
	start(seed); memcpy(snap, model_regs, sizeof(snap));
	ps(T_LVTMA_ENC, 2, 0x00031234, 0, 0, 0, 0, 0);
	effect("LVTMA encoder off", (struct effect[]){ { 0x7A80, 1 }, { 0 } });
	for (i = 0; i < 6; i++) {
		static const struct { int t; uint32_t a; } none[] = { { T_DAC1_ENC, 0x00011234 }, { T_DAC2_ENC, 0x00011234 },
			{ T_SOURCE, 0x0201 }, { 0, 0x1234 }, { 65, 0x1234 }, { T_LOAD, 0x00000010 } };
		start(seed); memcpy(snap, model_regs, sizeof(snap));
		ps(none[i].t, 3, none[i].a, 0x5678, 0, 0, 0, 0);
		effect("nothing to do", (struct effect[]){ { 0 } });
	}
	memset(p, 0xA5, sizeof(p));
	CHECK(!k_exec_words(48, p, 1) && p[0] == k_clock(0) && p[1] == 0xA5A5A5A5, "engine clock read back %u", p[0]);
	memset(p, 0xA5, sizeof(p));
	CHECK(!k_exec_words(47, p, 1) && p[0] == k_clock(1) && p[1] == 0xA5A5A5A5, "memory clock read back %u", p[0]);
}

/* ---------------------------------------------------------- whole mode set */
static uint32_t timing(int crtc, uint32_t r) { return rd(r + 0x800 * crtc); }

static void check_picture(int c, int o, const struct tmode *m, const char *when)
{
	const struct divs *d = &k_divs[c];
	int khz, vco, vt = m->vt, vd = m->vd, vss = m->vss;
	bool dual = m->clock > 165000;

	/* PLL: from the registers alone */
	khz = 27000LL * (rd(0x430 + 4 * c) >> 16) / rd(0x404 + 0x10 * c) / (rd(0x43C + 8 * c) & 0x7F);
	vco = khz * (int)(rd(0x43C + 8 * c) & 0x7F);
	CHECK(abs(khz - m->clock) * 1000LL <= m->clock * 5LL, "%s %s %s: %d kHz instead of %d", when, outs[o].name, m->name, khz, m->clock);
	CHECK(vco >= 645000 && vco <= 1105000, "%s VCO %d", m->name, vco);
	CHECK(d->valid && rd(0x400 + 0x10 * c) == 1 && rd(0x438 + 8 * c) == 1 && !(rd(0x408 + 0x10 * c) & 1), "PLL sources or lock");
	CHECK((model_read(0x450 + 4 * c) & 0x300003) == 0x300000, "PLL %d not locked", c + 1);
	CHECK((rd(0x480 + 4 * c) >> 16 & 1) == c, "CRTC %d has the wrong PLL", c + 1);
	/* CRTC */
	CHECK(timing(c, 0x6000) == m->ht - 1 && timing(c, 0x6020) == vt - 1, "%s total", m->name);
	CHECK((timing(c, 0x6004) >> 16) == m->ht - m->hss && (timing(c, 0x6004) & 0xFFFF) == m->ht - m->hss + m->hd, "%s hblank", m->name);
	CHECK((timing(c, 0x6024) >> 16) == vt - vss && (timing(c, 0x6024) & 0xFFFF) == vt - vss + vd, "%s vblank", m->name);
	CHECK(timing(c, 0x6008) == (m->hse - m->hss) << 16 && timing(c, 0x6028) == (m->vse - m->vss) << 16, "%s sync", m->name);
	CHECK(timing(c, 0x600C) == m->nhsync && timing(c, 0x602C) == m->nvsync, "%s polarity", m->name);
	CHECK((timing(c, 0x6080) & 0x01000001) == 1, "CRTC not running, control %08X", timing(c, 0x6080));
	CHECK(!(timing(c, 0x6084) & 0x100), "still blank");
	CHECK(!(timing(c, 0x60E0) & 1) && !(timing(c, 0x60E8) & 1) && !(timing(c, 0x6144) & 0x10000), "update lock left");
	CHECK(timing(c, 0x6100) & 1, "graphics plane off");
	CHECK(model_locked_writes == 0, "timing written under a lock");
	CHECK(model_pll_unlocked_use == 0, "PLL used before lock");
	/* output */
	switch (o) {
	case 0:
		CHECK((rd(0x7A84) & 0x10101) == c && (rd(0x7A80) & 0x01001011) == (0x1001 | (dual ? 0x01000000 : 0)), "LVTMA control %08X", rd(0x7A80));
		CHECK((rd(0x7B04) & 0x3E3E) == (dual ? 0x3E3E : 0x3E) && (rd(0x7B10) & 3) == 1 && rd(0x7B00) & 1, "LVTMA transmitter");
		break;
	case 1:
		CHECK((rd(0x7884) & 0x10101) == c && (rd(0x7880) & 0x01001011) == (0x1001 | (dual ? 0x01000000 : 0)), "TMDSA control %08X", rd(0x7880));
		CHECK((rd(0x7904) & 0x1F1F) == (dual ? 0x1F1F : 0x1F) && (rd(0x7910) & 3) == 1, "TMDSA transmitter");
		break;
	default:
		CHECK((rd(o == 2 ? 0x7804 : 0x7A04) & 3) == c && rd(o == 2 ? 0x7800 : 0x7A00) == 1 && rd(o == 2 ? 0x7850 : 0x7A50) == 0, "%s", outs[o].name);
	}
}

/* bits that end up different from radeonhd on purpose */
static uint32_t known(uint32_t r)
{
	bool firmware = start_seed == 0;        /* start state without rubbish: be strict */

	switch (r) {
	case 0x600C: case 0x602C: case 0x680C: case 0x682C:
		return 0xF;             /* sync polarity: bit 0 (guide); radeonhd writes bits 3 and 1 */
	case 0x7894:                    /* the kernel writes this one as a whole; bit 4 = truncation depth, */
		return firmware ? 0x10 : ~0x04010101u;          /* without effect, truncation is off */
	case 0x7A94:                    /* same, and the dither reset that radeonhd loses in a CARD16 */
		return firmware ? 0x04000010 : ~0x00010101u;
	case 0x60E0: case 0x68E0: case 0x60E8: case 0x68E8:
		return firmware ? 0 : 1;                        /* left over locks: we clear them */
	case 0x6144: case 0x6944:
		return firmware ? 0 : 0x10000;
	case 0x6100: case 0x6900:
		return firmware ? 0 : ~1u;                      /* the kernel writes it as a whole */
	}
	return 0;
}
static int known_hits;

static void compare_final(const char *what)
{
	static bool use[MODEL_REGS];
	int i;

	memset(use, 0, sizeof(use));
	for (i = 0; i < count_a; i++)
		if (log_a[i].type == EV_WRITE && log_a[i].src == SRC_ATOM)
			use[log_a[i].reg / 4] = true;
	for (i = 0; i < model_count; i++)
		if (model_log[i].type == EV_WRITE)
			use[model_log[i].reg / 4] = true;
	use[4] = false;                         /* scratch register, only the kernel's */
	for (i = 0; i < MODEL_REGS; i++) {
		if (!use[i])
			continue;
		known_hits += state_a[i] != model_regs[i] && known(i * 4);
		CHECK(!((state_a[i] ^ model_regs[i]) & ~known(i * 4)), "%s: register %04X ours %08X radeonhd %08X", what, i * 4, state_a[i], model_regs[i]);
	}
}

static void rhd_modeset(int c, int o, const struct tmode *m)
{
	int i;

	/* rhd_driver.c rhdSetMode(), one screen */
	r_crtc_mode(c, m);
	r_crtc_scale(c, m, NULL, 0);
	r_pll_set(c, &k_divs[c], m->clock);
	r_out_mode(outs[o].out, c, m);
	for (i = 0; i < 4; i++)
		if (i != o)
			r_out_power(outs[i].out, false);
	r_crtc_power(c, true);
	r_out_power(outs[o].out, true);
	r_crtc_blank(c, false);
}

static void whole(uint32_t seed)
{
	char what[80];
	int c, o, i;

	for (c = 0; c < 2; c++)
		for (o = 0; o < 4; o++)
			for (i = 0; i < NMODES; i++) {
				const struct tmode *m = &modes[i];

				if (!outs[o].tmds && m->clock > 165000)
					continue;
				start(seed);
				sprintf(what, "head %d %s %s", c + 1, outs[o].name, m->name);
				CHECK(k_setmode(c, outs[o].device, m) == 0, "%s refused", what);
				check_picture(c, o, m, what);
				again();
				r_out_power(outs[o].out, false);        /* radeonhd's own power state */
				start(seed);
				rhd_modeset(c, o, m);
				compare_final(what);
				/* off, on, and really disabled */
				start(seed);
				k_setmode(c, outs[o].device, m);
				memcpy(snap, model_regs, sizeof(snap));
				model_clear_log();
				k_dpms(c, outs[o].device, false);
				check_registers();
				CHECK(!(timing(c, 0x6080) & 1) && timing(c, 0x6084) & 0x100, "%s dpms off", what);
				k_dpms(c, outs[o].device, true);
				CHECK((rd(0x450 + 4 * c) & 3) == 0, "%s PLL after dpms", what);
				for (int r = 0; r < MODEL_REGS; r++)
					if (allowed(r * 4) && r != 4)
						CHECK(snap[r] == model_regs[r], "%s: %04X was %08X, after off and on %08X", what, r * 4, snap[r], model_regs[r]);
				model_clear_log();
				k_disable(c);
				check_registers();
				CHECK(!(timing(c, 0x6080) & 1) && (rd(0x450 + 4 * c) & 3) == 3, "%s disable: CRTC %08X PLL %08X", what, timing(c, 0x6080), rd(0x450 + 4 * c));
				if (o == 0) CHECK(!(rd(0x7B10) & 1) && !(rd(0x7B04) & 0x3E3E) && !(rd(0x7A80) & 1), "LVTMA off");
				if (o == 1) CHECK(!(rd(0x7910) & 1) && !(rd(0x7904) & 0x1F1F) && !(rd(0x7880) & 1), "TMDSA off");
				if (o >= 2) CHECK(rd(o == 2 ? 0x7800 : 0x7A00) == 0 && rd(o == 2 ? 0x7850 : 0x7A50) == 0x01010101, "DAC off");
			}
}

/* two screens: setting one must not disturb the other */
static void two_heads(uint32_t seed)
{
	static const int pairs[][2] = { { 0, 1 }, { 1, 0 }, { 0, 3 }, { 2, 1 }, { 2, 3 }, { 3, 2 } };
	unsigned p;
	int first, i;

	for (p = 0; p < sizeof(pairs) / sizeof(pairs[0]); p++)
		for (first = 0; first < 2; first++) {
			int a = first, b = !first, oa = pairs[p][a], ob = pairs[p][b];
			const struct tmode *ma = &modes[p % 5], *mb = &modes[(p + 2) % 5];

			start(seed);
			CHECK(!k_setmode(a, outs[oa].device, ma), "first screen");
			memcpy(snap, model_regs, sizeof(snap));
			model_clear_log();
			CHECK(!k_setmode(b, outs[ob].device, mb), "second screen");
			check_registers();
			check_picture(a, oa, ma, "first of two");
			check_picture(b, ob, mb, "second of two");
			for (i = 0; i < model_count; i++) {
				const struct event *e = &model_log[i];
				uint32_t r = e->reg;
				bool own_crtc = r >= 0x6000 + 0x800 * a && r < 0x6800 + 0x800 * a;
				bool own_pll = r >= 0x400 && r < 0x490 && (r == 0x480 + 4 * a || (r >= 0x400 + 0x10 * a && r < 0x410 + 0x10 * a) ||
					r == 0x430 + 4 * a || r == 0x438 + 8 * a || r == 0x43C + 8 * a || r == 0x448 + 4 * a || r == 0x458 + 4 * a);

				if (e->type == EV_WRITE && e->src == SRC_ATOM && r != 0x10)
					CHECK(!own_crtc && !own_pll && !(r == 0x450 + 4 * a && (e->val & 3)), "second screen wrote %04X of the first", r);
			}
			model_clear_log();
			k_disable(b);
			check_picture(a, oa, ma, "after the other went off");
			k_disable(a);
		}
}

/* scaling modes a user can pick */
static void scaling(void)
{
	int c, type;

	for (c = 0; c < 2; c++)
		for (type = 1; type < 3; type++) {
			k_set_rmx(9, type, &modes[0]);
			start(0);
			CHECK(!k_setmode(c, 9, &modes[4]), "scaled mode");
			check_registers();
			CHECK(timing(c, 0x6000) == modes[0].ht - 1, "native timing with scaler: %d", timing(c, 0x6000));
			CHECK(timing(c, 0x6590) == (type == 1) && timing(c, 0x659C) == (type == 1 ? 0 : 1), "scaler mode %d", type);
			k_disable(c);
			k_set_rmx(9, 0, NULL);
		}
}

/* bits that never come: every call must return, the driver must not hang */
static void stuck(void)
{
	static const int dev[2] = { 9, 3 };
	uint64_t t;
	int c, i, worst = 0;

	for (c = 0; c < 2; c++) {
		start(0);
		model_pll_stuck[0] = model_pll_stuck[1] = model_crtc_stuck[0] = model_crtc_stuck[1] = true;
		t = model_time;
		k_setmode(c, dev[c], &modes[0]);
		k_dpms(c, dev[c], false);
		k_dpms(c, dev[c], true);
		k_disable(c);
		if (model_time - t > (uint64_t)worst)
			worst = model_time - t;
		check_registers();
	}
	CHECK(worst < 3000000, "%d us", worst);
	printf("  nothing ever locks or stops: mode set, off, on, disable together take %d ms and return\n", worst / 1000);
	/* and then the same final PLL state as radeonhd */
	stuck_pll = true;
	for (i = 1; i < 20; i++) {
		struct divs d = { 3, 80, 5, true };
		start(i * 7919); ps(T_PIXCLK, 3, 14400 | d.ref << 16, d.fb | d.post << 16, 0, 0, 0, 0); again(); r_pll_set(0, &d, 144000);
		same_steps("PLL set, never locks", NULL, false);
	}
	stuck_pll = false;
}

/* nonsense parameters and nonsense registers: ends, and stays inside the list */
static void nonsense(void)
{
	uint32_t p[32], s = 0x12345;
	int n, t, i;
	uint64_t t0;

	for (n = 0; n < 4000; n++)
		for (t = 0; t < 81; t++) {
			if (n && k_missing[t])
				continue;
			for (i = 0; i < 32; i++) {
				s ^= s << 13; s ^= s >> 17; s ^= s << 5;
				p[i] = n & 1 ? s : s & 0x03010301;
			}
			if (n % 16 == 0 || t == 0)
				start(s);
			model_clear_log();
			model_pll_stuck[0] = n & 2;
			model_crtc_stuck[1] = n & 4;
			t0 = model_time;
			k_exec_words(t, p, 8);
			CHECK(model_time - t0 < 400000, "table %d took %lld us", t, (long long)(model_time - t0));
			check_registers();
		}
	for (t = n = 0; t < 81; t++)
		n += !k_missing[t];
	printf("  %d tables exist, the other %d return an error without touching anything\n", n, 81 - n);
}

/* first PLL never set by the firmware: borrow the analog setting of the other */
static void analog(void)
{
	int c;

	for (c = 0; c < 2; c++) {
		start(0);
		model_regs[(0x448 + 4 * c) / 4] = 0;
		model_regs[(0x44C - 4 * c) / 4] = 0x12345678;
		k_setmode(c, 9, &modes[0]);
		CHECK(rd(0x448 + 4 * c) == 0x12345678, "analog value %08X", rd(0x448 + 4 * c));
		k_disable(c);
	}
}

static void print_calls(void)
{
	int i;

	printf("  tables the kernel code called in these mode sets:");
	for (i = 0; i < 128; i++)
		if (k_calls[i])
			printf(" %s%s", k_table_name(i), k_missing[i] ? "(absent)" : "");
	printf("\n");
}

static void section(const char *name)
{
	static int f, c;
	static const char *prev;

	if (prev)
		printf("%s: %s (%d checks)\n", fails == f ? "PASS" : "FAIL", prev, checks - c);
	prev = name;
	f = fails;
	c = checks;
}

int main(int argc, char **argv)
{
	int r, i, k, seeds = argc > 3 ? atoi(argv[3]) : 60;

	setvbuf(stdout, NULL, _IOLBF, 0);
	coherent = argc > 2 && atoi(argv[2]);
	r_init(0x7249);
	model_reset(0);
	section("the kernel reads the file, checks the header and builds connectors, encoders, DDC, hotplug, clocks");
	r = k_load(argv[1]);
	kstub_errors = 0;                       /* "no PCI I/O BAR" is only this test's lack of one */
	CHECK(r == 0, "load returns %d", r);
	if (r)
		return 1;
	k_dump_setup();
	CHECK(k_check_setup() == 0, "layout");
	k_set_coherent(coherent);
	section("no path sets engine clock, memory clock or voltage");
	k_pm_paths();
	CHECK(kstub_errors == 0, "clock or voltage path");
	section("each table alone: same writes, values, order and delays as radeonhd, random start states");
	for (i = 0; i < seeds; i++)
		steps(i * 2654435761u);
	section("tables without a radeonhd counterpart, and the off paths: exact effect and nothing else");
	for (i = 0; i < seeds / 4 + 1; i++)
		effects(i * 69069u);
	memset(k_calls, 0, 128 * sizeof(int));
	memset(k_missing, 0, 128 * sizeof(int));
	section("whole mode sets through the kernel code: correct picture setup, same final registers as radeonhd");
	for (i = 0; i < seeds / 4 + 1; i++)
		whole(i * 40503u);
	section("two screens, second one does not disturb the first");
	for (i = 0; i < seeds / 4 + 1; i++)
		two_heads(i * 9176u);
	section("scaling to a panel (full, centered)");
	scaling();
	print_calls();
	section("lock bit or stop bit never comes");
	stuck();
	section("random parameters and random registers: always ends, only listed registers");
	nonsense();
	section("missing PLL analog value is taken from the other PLL");
	analog();
	section("load detection as the kernel reads it");
	for (i = 0; i < 4; i++) {
		start(0);
		model_dac_load[0] = i & 1 ? 0xE : 0;
		model_dac_load[1] = i & 2 ? 0xE : 4;
		CHECK(k_dac_detect(0) == (i & 1) && k_dac_detect(4) == !!(i & 2), "detect %d", i);
	}
	section("mode set after the kernel stopped the CRTCs for a memory controller change");
	for (i = 0; i < 2; i++) {
		start(0);
		k_setmode(i, 9 - 6 * i, &modes[0]);
		k_mc_stop_resume();
		CHECK(!(timing(i, 0x6080) & 1), "kernel stops the CRTC");
		model_clear_log();
		k_setmode(i, 9 - 6 * i, &modes[0]);
		check_picture(i, i, &modes[0], "after mc_stop");
		k_disable(i);
	}
	section("no error, warning, bad parameter index or PLL/MC index access in all of the above");
	CHECK(kstub_errors == 0, "%d errors", kstub_errors);
	CHECK(k_bad_space() == 0, "%d index accesses", k_bad_space());
	section(NULL);
	printf("registers with an intended difference from radeonhd, see known() in test.c: %d\n", known_hits);
	printf("registers written by the tables:");
	for (i = k = 0; i < MODEL_REGS; i++)
		if (touched[i])
			printf("%s%04X", k++ % 16 ? " " : "\n  ", i * 4);
	printf("\n%d checks, %d failed\n", checks, fails);
	return fails != 0;
}
