/* SPDX-License-Identifier: MIT */
/* Drives the original radeonhd functions against the register model. */
#include "xf86.h"
#include "rhd.h"
#include "rhd_connector.h"
#include "rhd_output.h"
#include "rhd_crtc.h"
#include "rhd_pll.h"
#include "rhd_mc.h"
#include "rhd_acpi.h"
#include "model.h"

static struct RHDRec *rhd;
static ScrnInfoRec scrn;
static ScrnInfoPtr screens[1] = { &scrn };
ScrnInfoPtr *xf86Screens = screens;
static struct rhdOutput *out[R_OUTPUTS];

/* what the copied files call outside themselves */
void RHDDebug(int s, const char *f, ...) { }
void RHDDebugCont(const char *f, ...) { }
void RHDDebugVerb(int s, int v, const char *f, ...) { }
void RHDDebugContVerb(int v, const char *f, ...) { }
void RhdAssertFailed(const char *str, const char *file, int line, const char *func)
{ fprintf(stderr, "radeonhd assertion %s %s:%d\n", str, file, line); abort(); }
void RhdAssertFailedFormat(const char *str, const char *file, int line, const char *func, const char *f, ...)
{ RhdAssertFailed(str, file, line, func); }
Bool RHDUseAtom(RHDPtr p, enum RHD_CHIPSETS *b, enum atomSubSystem s) { return FALSE; }
Bool RHDIsIGP(enum RHD_CHIPSETS c) { return FALSE; }
void RHDMCTuneAccessForDisplay(RHDPtr p, int c, DisplayModePtr m, DisplayModePtr s) { }
struct rhdHdmi *RHDHdmiInit(RHDPtr p, struct rhdOutput *o) { return NULL; }
void RHDHdmiSetMode(struct rhdHdmi *h, DisplayModePtr m) { }
void RHDHdmiEnable(struct rhdHdmi *h, Bool e) { }
void RHDHdmiSave(struct rhdHdmi *h) { }
void RHDHdmiRestore(struct rhdHdmi *h) { }
void RHDHdmiDestroy(struct rhdHdmi *h) { }

static void enter(void) { model_src = SRC_RHD; }
static void leave(void) { model_src = SRC_DRIVER; }

static DisplayModePtr mode(const struct tmode *m)
{
	static DisplayModeRec d[4];
	static int n;
	DisplayModePtr p = &d[n++ & 3];

	memset(p, 0, sizeof(*p));
	p->name = (char *)m->name;
	p->Clock = p->SynthClock = m->clock;
	p->HDisplay = p->CrtcHDisplay = p->CrtcHBlankStart = m->hd;
	p->HSyncStart = p->CrtcHSyncStart = m->hss;
	p->HSyncEnd = p->CrtcHSyncEnd = m->hse;
	p->HTotal = p->CrtcHTotal = p->CrtcHBlankEnd = m->ht;
	p->VDisplay = p->CrtcVDisplay = p->CrtcVBlankStart = m->vd;
	p->VSyncStart = p->CrtcVSyncStart = m->vss;
	p->VSyncEnd = p->CrtcVSyncEnd = m->vse;
	p->VTotal = p->CrtcVTotal = p->CrtcVBlankEnd = m->vt;
	p->Flags = (m->nhsync ? V_NHSYNC : V_PHSYNC) | (m->nvsync ? V_NVSYNC : V_PVSYNC);
	if (m->interlace)
		p->Flags |= V_INTERLACE;
	return p;
}

void r_init(unsigned pci_id)
{
	int i;

	rhd = calloc(1, sizeof(*rhd));
	scrn.driverPrivate = rhd;
	rhd->ChipSet = RHD_R580;
	rhd->PciDeviceID = pci_id;
	rhd->cardType = RHD_CARD_PCIE;
	RHDPLLsInit(rhd);
	RHDCrtcsInit(rhd);
	out[R_DACA] = RHDDACAInit(rhd);
	out[R_DACB] = RHDDACBInit(rhd);
	out[R_TMDSA] = RHDTMDSAInit(rhd);
	out[R_LVTMA] = RHDLVTMAInit(rhd, RHD_CONNECTOR_DVI);
	for (i = 0; i < 2; i++)
		rhd->Crtc[i]->PLL = rhd->PLLs[i];
}

void r_pll_set(int pll, const struct divs *d, int clock)
{
	enter();
	rhd->PLLs[pll]->Set(rhd->PLLs[pll], clock, d->ref, d->fb, d->post);
	leave();
}

void r_pll_power(int pll, bool on)
{
	enter();
	rhd->PLLs[pll]->Power(rhd->PLLs[pll], on ? RHD_POWER_ON : RHD_POWER_SHUTDOWN);
	leave();
}

/* radeonhd's own choice of dividers, for information */
int r_pll_calc(int pll, int clock, struct divs *d)
{
	static uint32_t save[MODEL_REGS];

	memcpy(save, model_regs, sizeof(save));
	enter();
	RHDPLLSet(rhd->PLLs[pll], clock);
	leave();
	d->ref = model_regs[(0x404 + 0x10 * pll) / 4];
	d->fb = model_regs[(0x430 + 4 * pll) / 4] >> 16;
	d->post = model_regs[(0x43C + 8 * pll) / 4] & 0x7F;
	memcpy(model_regs, save, sizeof(save));
	return 27000 * d->fb / d->ref / d->post;
}

void r_crtc_mode(int crtc, const struct tmode *m)
{
	enter();
	rhd->Crtc[crtc]->ModeSet(rhd->Crtc[crtc], mode(m));
	leave();
}

void r_crtc_scale(int crtc, const struct tmode *m, const struct tmode *to, int type)
{
	static const int t[] = { RHD_CRTC_SCALE_TYPE_NONE, RHD_CRTC_SCALE_TYPE_SCALE, RHD_CRTC_SCALE_TYPE_CENTER };

	enter();
	rhd->Crtc[crtc]->ScaleSet(rhd->Crtc[crtc], t[type], mode(m), to ? mode(to) : NULL);
	leave();
}

void r_crtc_power(int crtc, bool on)
{
	enter();
	rhd->Crtc[crtc]->Power(rhd->Crtc[crtc], on ? RHD_POWER_ON : RHD_POWER_SHUTDOWN);
	leave();
}

void r_crtc_blank(int crtc, bool blank)
{
	enter();
	rhd->Crtc[crtc]->Blank(rhd->Crtc[crtc], blank);
	leave();
}

void r_out_mode(int o, int crtc, const struct tmode *m)
{
	enter();
	out[o]->Crtc = rhd->Crtc[crtc];
	out[o]->SensedType = RHD_SENSED_VGA;
	out[o]->Mode(out[o], mode(m));
	leave();
}

void r_out_power(int o, bool on)
{
	enter();
	out[o]->Power(out[o], on ? RHD_POWER_ON : RHD_POWER_SHUTDOWN);
	leave();
}

void r_out_coherent(int o, bool on)
{
	union rhdPropertyData v = { .Bool = on };

	out[o]->Property(out[o], rhdPropertySet, RHD_OUTPUT_COHERENT, &v);
}

int r_out_sense(int o)
{
	static struct rhdConnector c = { .Type = RHD_CONNECTOR_VGA };
	int r;

	enter();
	r = out[o]->Sense(out[o], &c);
	leave();
	return r == RHD_SENSED_VGA;
}
