/* SPDX-License-Identifier: MIT */
/* Simulated R580 display registers, shared by both sides of the test. */
#ifndef MODEL_H
#define MODEL_H
#include <stdint.h>
#include <stdbool.h>

#define MODEL_REGS 0x4000                       /* 64 KB */
enum { EV_READ, EV_WRITE, EV_DELAY };
enum { SRC_DRIVER, SRC_ATOM, SRC_RHD };
struct event { uint8_t type, src; uint16_t table; uint32_t reg, val, old; };

extern uint32_t model_regs[MODEL_REGS];
extern struct event *model_log;
extern int model_count;
extern int model_src, model_table;              /* who is acting now */
extern uint64_t model_time;                     /* us */
extern bool model_pll_stuck[2], model_crtc_stuck[2];
extern unsigned model_dac_load[2];              /* comparator answer, bits 3:1 */
extern int model_pll_unlocked_use;              /* POST_DIV_SRC switched without lock */
extern int model_locked_writes;                 /* timing written under an update lock */

uint32_t model_read(uint32_t reg);
void model_write(uint32_t reg, uint32_t val);
void model_delay(unsigned int us);
void model_reset(uint32_t seed);                /* 0: plausible firmware state, else random */
void model_sync(void);
void model_clear_log(void);
uint32_t model_status_bits(uint32_t reg);       /* read only bits, not to be compared */

struct tmode {
	const char *name;
	int clock;                              /* kHz */
	int hd, hss, hse, ht, vd, vss, vse, vt;
	bool nhsync, nvsync, interlace;
};
struct divs { int ref, fb, post; bool valid; };

/* kernel side */
int k_load(const char *dir);                    /* through radeon_get_bios, atom parse, connectors */
int k_encoder(int device);                      /* index for an ATOM device number */
int k_setmode(int crtc, int device, const struct tmode *m);
void k_disable(int crtc);
void k_dpms(int crtc, int device, bool on);
void k_disable_unused(void);
void k_set_coherent(bool on);
void k_set_rmx(int device, int type, const struct tmode *native);       /* 0 off, 1 full, 2 center */
int k_exec(int index, void *params, int dwords);
int k_exec_words(int index, uint32_t *ps, int dwords);
int k_dac_detect(int device);
void k_mc_stop_resume(void);
void k_dump_setup(void);
int k_check_setup(void);
extern struct divs k_divs[2];                   /* last dividers sent to SetPixelClock */
extern int k_calls[128], k_missing[128];
extern int kstub_verbose, kstub_errors;
const char *k_table_name(int index);
void k_pm_paths(void);
int k_bad_space(void);                          /* PLL and MC index accesses */
uint32_t k_clock(int memory);                    /* default from the BIOS, 10 kHz */

/* radeonhd side */
enum { R_DACA, R_DACB, R_TMDSA, R_LVTMA, R_OUTPUTS };
void r_init(unsigned pci_id);
void r_pll_set(int pll, const struct divs *d, int clock);
void r_pll_power(int pll, bool on);
void r_crtc_mode(int crtc, const struct tmode *m);
void r_crtc_scale(int crtc, const struct tmode *m, const struct tmode *to, int type);
void r_crtc_power(int crtc, bool on);
void r_crtc_blank(int crtc, bool blank);
void r_out_mode(int out, int crtc, const struct tmode *m);
void r_out_power(int out, bool on);
void r_out_coherent(int out, bool on);
int r_out_sense(int out);
int r_pll_calc(int pll, int clock, struct divs *d);
#endif
