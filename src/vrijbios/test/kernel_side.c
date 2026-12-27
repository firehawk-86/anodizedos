/* SPDX-License-Identifier: GPL-2.0 */
/* Drives the unmodified radeon files: BIOS file check, atom_parse, table
 * parsing and the legacy mode setting callbacks, in the order of
 * drm_crtc_helper_set_mode() in drivers/gpu/drm/drm_crtc_helper.c. */
#include "kstub.h"
#include <drm/radeon_drm.h>
#include "radeon.h"
#include "radeon_asic.h"
#include "atom.h"
#include "radeon_atombios.h"
#include "model.h"

int kstub_verbose, kstub_errors;
struct drm_device *kstub_dev;
int radeon_audio, radeon_backlight = -1, radeon_r4xx_atom, radeon_dynclks = -1;
struct divs k_divs[2];
int k_calls[128], k_missing[128];

static struct radeon_device *rdev;
static struct pci_dev pdev = { .vendor = 0x1002, .device = 0x7244, .subsystem_vendor = 0x106b };
static struct radeon_asic asic;
static const char *fwdir;
static struct radeon_i2c_bus_rec recs[16];
static int nrecs;
static int bad_space;

bool radeon_get_bios(struct radeon_device *rdev);

/* ------------------------------------------------ outside world of the driver */
struct firmware { size_t size; const u8 *data; };
int firmware_request_nowarn(const struct firmware **fw, const char *name, struct device *dev)
{
	struct firmware *f;
	char path[512];
	FILE *in;
	u8 *buf;

	snprintf(path, sizeof(path), "%s/%s", fwdir, strrchr(name, '/') + 1);
	in = fopen(path, "rb");
	if (!in)
		return -ENOENT;
	f = calloc(1, sizeof(*f));
	buf = malloc(1 << 20);
	f->size = fread(buf, 1, 1 << 20, in);
	f->data = buf;
	fclose(in);
	*fw = f;
	return 0;
}
void release_firmware(const struct firmware *fw) { free((void *)fw->data); free((void *)fw); }

static uint32_t no_read(struct radeon_device *r, uint32_t reg) { bad_space++; return 0; }
static void no_write(struct radeon_device *r, uint32_t reg, uint32_t v) { bad_space++; }

void kstub_set_crtcinfo(struct drm_display_mode *p, int flags)
{
	p->crtc_clock = p->clock;
	p->crtc_hdisplay = p->crtc_hblank_start = p->hdisplay;
	p->crtc_hsync_start = p->hsync_start; p->crtc_hsync_end = p->hsync_end;
	p->crtc_htotal = p->crtc_hblank_end = p->htotal;
	p->crtc_vdisplay = p->vdisplay; p->crtc_vsync_start = p->vsync_start;
	p->crtc_vsync_end = p->vsync_end; p->crtc_vtotal = p->vtotal;
	if ((p->flags & DRM_MODE_FLAG_INTERLACE) && (flags & CRTC_INTERLACE_HALVE_V)) {
		p->crtc_vdisplay /= 2; p->crtc_vsync_start /= 2; p->crtc_vsync_end /= 2; p->crtc_vtotal /= 2;
	}
	p->crtc_vblank_start = p->crtc_vdisplay;
	p->crtc_vblank_end = p->crtc_vtotal;
}

/* as in drm_crtc_helper.c */
bool drm_helper_encoder_in_use(struct drm_encoder *e)
{
	struct drm_connector *c;

	list_for_each_entry(c, &e->dev->mode_config.connector_list, head)
		if (c->encoder == e)
			return true;
	return false;
}
static void wait_vblank(struct radeon_device *r, int crtc) { model_delay(16000); }
int drm_connector_attach_encoder(struct drm_connector *c, struct drm_encoder *e) { return 0; }
int radeon_get_monitor_bpc(struct drm_connector *c) { return 8; }
u16 radeon_connector_encoder_get_dp_bridge_encoder_id(struct drm_connector *c) { return 0; }
void radeon_crtc_load_lut(struct drm_crtc *c) { }
void radeon_cursor_reset(struct drm_crtc *c) { }
void radeon_pm_compute_clocks(struct radeon_device *r) { }
int radeon_bo_pin(struct radeon_bo *bo, u32 domain, u64 *addr) { if (addr) *addr = 0; return 0; }
void radeon_bo_unpin(struct radeon_bo *bo) { }
void radeon_bo_get_tiling_flags(struct radeon_bo *bo, u32 *t, u32 *p) { if (t) *t = 0; if (p) *p = 0; }
void radeon_router_select_cd_port(struct radeon_connector *c) { }
u32 radeon_get_vblank(struct radeon_device *r, int crtc) { return model_time / 16000; }
int radeon_mc_wait_idle_ok(struct radeon_device *r) { return 0; }

struct radeon_i2c_chan *radeon_i2c_create(struct drm_device *dev, struct radeon_i2c_bus_rec *rec, const char *name)
{
	recs[nrecs++] = *rec;
	return NULL;
}
struct radeon_i2c_chan *radeon_i2c_lookup(struct radeon_device *r, struct radeon_i2c_bus_rec *b) { return NULL; }

/* radeon_connectors.c without the parts that need a real drm core */
void radeon_add_atom_connector(struct drm_device *dev, uint32_t connector_id, uint32_t supported_device,
			       int connector_type, struct radeon_i2c_bus_rec *i2c_bus, uint32_t igp_lane_info,
			       uint16_t connector_object_id, struct radeon_hpd *hpd, struct radeon_router *router)
{
	struct radeon_connector *c = calloc(1, sizeof(*c));

	c->base.dev = dev;
	c->base.connector_type = connector_type;
	c->connector_id = connector_id;
	c->devices = supported_device;
	c->connector_object_id = connector_object_id;
	c->hpd = *hpd;
	c->dac_load_detect = true;
	c->ddc_bus = calloc(1, sizeof(*c->ddc_bus));
	c->ddc_bus->rec = *i2c_bus;
	c->con_priv = calloc(1, sizeof(struct radeon_connector_atom_dig));
	list_add_tail(&c->base.head, &dev->mode_config.connector_list);
}

/* ------------------------------------------------ watch every table call */
int __real_atom_execute_table(struct atom_context *ctx, int index, uint32_t *params, int params_size);
int __wrap_atom_execute_table(struct atom_context *ctx, int index, uint32_t *params, int params_size)
{
	int r;

	k_calls[index]++;
	if (index == GetIndexIntoMasterTable(COMMAND, SetPixelClock)) {
		PIXEL_CLOCK_PARAMETERS_V2 *p = (void *)params;
		if (p->usPixelClock && p->ucPpll < 2)
			k_divs[p->ucPpll] = (struct divs){ le16_to_cpu(p->usRefDiv), le16_to_cpu(p->usFbDiv), p->ucPostDiv, true };
	}
	model_src = SRC_ATOM;
	model_table = index;
	r = __real_atom_execute_table(ctx, index, params, params_size);
	model_src = SRC_DRIVER;
	if (r)
		k_missing[index]++;
	if (kstub_verbose)
		printf("  table %-32s ret %d\n", k_table_name(index), r);
	return r;
}

const char *k_table_name(int index)
{
	static const char *const n[] = {
#define T(x) [GetIndexIntoMasterTable(COMMAND, x)] = #x
		T(ASIC_Init), T(EnableCRTCMemReq), T(SetEngineClock), T(SetMemoryClock), T(SetPixelClock),
		T(EnableDispPowerGating), T(DAC_LoadDetection), T(LVTMAEncoderControl), T(DAC1EncoderControl),
		T(DAC2EncoderControl), T(TMDSAEncoderControl), T(EnableScaler), T(BlankCRTC), T(EnableCRTC),
		T(SetCRTC_Timing), T(SetCRTC_OverScan), T(SelectCRTC_Source), T(UpdateCRTC_DoubleBufferRegisters),
		T(GetMemoryClock), T(GetEngineClock), T(SetCRTC_UsingDTDTiming), T(LVTMAOutputControl),
		T(EnableSpreadSpectrumOnPPLL), T(TMDSAOutputControl), T(SetVoltage), T(DAC1OutputControl),
		T(DAC2OutputControl), T(EnableYUV), T(DynamicClockGating), T(ComputeMemoryEnginePLL),
		T(DynamicMemorySettings),
#undef T
	};
	return index < (int)ARRAY_SIZE(n) && n[index] ? n[index] : "?";
}

/* ------------------------------------------------ setup */
static struct drm_plane planes[2];
static struct drm_format_info fmt = { DRM_FORMAT_XRGB8888, { 4 } };
static struct drm_framebuffer fbs[2];
static struct radeon_bo bo;
static struct ttm_resource res;

int k_load(const char *dir)
{
	int i;

	fwdir = dir;
	rdev = calloc(1, sizeof(*rdev));
	rdev->pdev = &pdev;
	rdev->dev = &pdev.dev;
	rdev->ddev.dev = &pdev.dev;
	rdev->ddev.dev_private = rdev;
	pdev.dev.driver_data = rdev;
	kstub_dev = &rdev->ddev;
	rdev->family = CHIP_R580;
	rdev->flags = CHIP_R580 | RADEON_IS_PCIE;
	rdev->rmmio = (void *)model_mmio;
	rdev->rmmio_size = 0x10000;
	rdev->num_crtc = 2;
	rdev->usec_timeout = 100000;
	rdev->asic = &asic;
	rdev->pll_rreg = rdev->mc_rreg = no_read;
	rdev->pll_wreg = rdev->mc_wreg = no_write;
	asic.display.get_vblank_counter = radeon_get_vblank;
	asic.display.wait_for_vblank = wait_vblank;
	asic.display.bandwidth_update = rv515_bandwidth_update;
	asic.mc_wait_for_idle = radeon_mc_wait_idle_ok;
	/* as radeon_asic.c r520_asic, power management part */
	asic.pm.get_engine_clock = radeon_atom_get_engine_clock;
	asic.pm.set_engine_clock = radeon_atom_set_engine_clock;
	asic.pm.get_memory_clock = radeon_atom_get_memory_clock;
	asic.pm.set_memory_clock = radeon_atom_set_memory_clock;
	INIT_LIST_HEAD(&rdev->ddev.mode_config.encoder_list);
	INIT_LIST_HEAD(&rdev->ddev.mode_config.connector_list);
	INIT_LIST_HEAD(&rdev->ddev.mode_config.crtc_list);
	if (!radeon_get_bios(rdev))
		return -1;
	if (!rdev->is_atom_bios)
		return -2;
	if (radeon_atombios_init(rdev))
		return -3;
	radeon_get_clock_info(&rdev->ddev);
	rdev->pm.current_sclk = rdev->clock.default_sclk;       /* radeon_pm_init */
	rdev->pm.current_mclk = rdev->clock.default_mclk;
	radeon_update_bandwidth_info(rdev);
	radeon_atombios_i2c_init(rdev);
	bo.tbo.resource = &res;
	res.mem_type = TTM_PL_VRAM;
	for (i = 0; i < 2; i++) {
		struct radeon_crtc *c = calloc(1, sizeof(*c));

		c->base.dev = &rdev->ddev;
		c->base.primary = &planes[i];
		c->crtc_id = i;
		c->bpc = 8;
		c->pll_id = ATOM_PPLL_INVALID;
		fbs[i] = (struct drm_framebuffer){ .format = &fmt, .obj = { &bo.tbo.base } };
		radeon_atombios_init_crtc(&rdev->ddev, c);
		rdev->mode_info.crtcs[i] = c;
		list_add_tail(&c->base.head, &rdev->ddev.mode_config.crtc_list);
	}
	/* first choice of radeon_setup_enc_conn() */
	if (!radeon_get_atom_connector_info_from_supported_devices_table(&rdev->ddev))
		return -4;
	rdev->mode_info.mode_config_initialized = true;
	return 0;
}

static struct drm_encoder *enc(int device)
{
	struct drm_encoder *e;

	list_for_each_entry(e, &rdev->ddev.mode_config.encoder_list, head)
		if (to_radeon_encoder(e)->devices & (1 << device))
			return e;
	abort();
}

static struct drm_connector *con(int device)
{
	struct drm_connector *c;

	list_for_each_entry(c, &rdev->ddev.mode_config.connector_list, head)
		if (to_radeon_connector(c)->devices & (1 << device))
			return c;
	abort();
}

static void disable_encoder(struct drm_encoder *e)
{
	const struct drm_encoder_helper_funcs *f = e->helper_private;

	if (f->disable)
		f->disable(e);
	else
		f->dpms(e, DRM_MODE_DPMS_OFF);
}

int k_setmode(int crtc_id, int device, const struct tmode *m)
{
	struct drm_crtc *crtc = &rdev->mode_info.crtcs[crtc_id]->base;
	const struct drm_crtc_helper_funcs *cf = crtc->helper_private;
	struct drm_encoder *e = enc(device), *o;
	const struct drm_encoder_helper_funcs *ef = e->helper_private;
	struct drm_connector *c = con(device);
	struct drm_display_mode mode = { .clock = m->clock,
		.hdisplay = m->hd, .hsync_start = m->hss, .hsync_end = m->hse, .htotal = m->ht,
		.vdisplay = m->vd, .vsync_start = m->vss, .vsync_end = m->vse, .vtotal = m->vt,
		.flags = (m->nhsync ? DRM_MODE_FLAG_NHSYNC : DRM_MODE_FLAG_PHSYNC) |
			 (m->nvsync ? DRM_MODE_FLAG_NVSYNC : DRM_MODE_FLAG_PVSYNC) |
			 (m->interlace ? DRM_MODE_FLAG_INTERLACE : 0) }, adj;

	list_for_each_entry(o, &rdev->ddev.mode_config.encoder_list, head)
		if (o != e && (o->crtc == crtc || !drm_helper_encoder_in_use(o)))
			o->crtc = NULL;
	e->crtc = crtc;
	c->encoder = e;
	/* radeon_dvi_detect sets this from the monitor's EDID */
	to_radeon_connector(c)->use_digital = device == 3 || device == 9;
	crtc->enabled = true;
	fbs[crtc_id].width = m->hd;
	fbs[crtc_id].height = m->vd;
	fbs[crtc_id].pitches[0] = m->hd * 4;
	crtc->primary->fb = &fbs[crtc_id];
	drm_mode_set_crtcinfo(&mode, 0);
	adj = mode;
	crtc->mode = mode;
	if (!ef->mode_fixup(e, &mode, &adj) || !cf->mode_fixup(crtc, &mode, &adj))
		return -1;
	crtc->hwmode = adj;
	ef->prepare(e);
	list_for_each_entry(o, &rdev->ddev.mode_config.encoder_list, head)
		if (!o->crtc)
			disable_encoder(o);
	cf->prepare(crtc);
	if (cf->mode_set(crtc, &mode, &adj, 0, 0, NULL))
		return -2;
	ef->mode_set(e, &mode, &adj);
	cf->commit(crtc);
	ef->commit(e);
	return 0;
}

/* drm_helper_disable_unused_functions */
void k_disable(int crtc_id)
{
	struct drm_crtc *crtc = &rdev->mode_info.crtcs[crtc_id]->base;
	const struct drm_crtc_helper_funcs *cf = crtc->helper_private;
	struct drm_encoder *e;
	struct drm_connector *c;

	list_for_each_entry(c, &rdev->ddev.mode_config.connector_list, head)
		if (c->encoder && c->encoder->crtc == crtc)
			c->encoder = NULL;
	list_for_each_entry(e, &rdev->ddev.mode_config.encoder_list, head)
		if (!drm_helper_encoder_in_use(e)) {
			disable_encoder(e);
			e->crtc = NULL;
		}
	crtc->enabled = false;
	cf->disable(crtc);
	crtc->primary->fb = NULL;
}

void k_disable_unused(void)
{
	struct drm_encoder *e;
	int i;

	list_for_each_entry(e, &rdev->ddev.mode_config.encoder_list, head)
		if (!e->crtc)
			disable_encoder(e);
	for (i = 0; i < 2; i++)
		if (!rdev->mode_info.crtcs[i]->base.enabled)
			((struct drm_crtc_helper_funcs *)rdev->mode_info.crtcs[i]->base.helper_private)->disable(&rdev->mode_info.crtcs[i]->base);
}

void k_dpms(int crtc_id, int device, bool on)
{
	struct drm_crtc *crtc = &rdev->mode_info.crtcs[crtc_id]->base;
	const struct drm_crtc_helper_funcs *cf = crtc->helper_private;
	struct drm_encoder *e = enc(device);
	const struct drm_encoder_helper_funcs *ef = e->helper_private;

	if (on) {
		cf->dpms(crtc, DRM_MODE_DPMS_ON);
		ef->dpms(e, DRM_MODE_DPMS_ON);
	} else {
		ef->dpms(e, DRM_MODE_DPMS_OFF);
		cf->dpms(crtc, DRM_MODE_DPMS_OFF);
	}
}

void k_set_coherent(bool on)
{
	((struct radeon_encoder_atom_dig *)to_radeon_encoder(enc(3))->enc_priv)->coherent_mode = on;
	((struct radeon_encoder_atom_dig *)to_radeon_encoder(enc(9))->enc_priv)->coherent_mode = on;
}

void k_set_rmx(int device, int type, const struct tmode *n)
{
	struct radeon_encoder *r = to_radeon_encoder(enc(device));

	r->rmx_type = type == 0 ? RMX_OFF : type == 1 ? RMX_FULL : RMX_CENTER;
	if (!n)
		return;
	r->native_mode = (struct drm_display_mode){ .clock = n->clock,
		.hdisplay = n->hd, .hsync_start = n->hss, .hsync_end = n->hse, .htotal = n->ht,
		.vdisplay = n->vd, .vsync_start = n->vss, .vsync_end = n->vse, .vtotal = n->vt };
}

int k_exec(int index, void *params, int dwords)
{
	return atom_execute_table(rdev->mode_info.atom_context, index, params, dwords);
}

/* values in CPU order, stored little endian like the driver's structs */
int k_exec_words(int index, uint32_t *ps, int dwords)
{
	int i, r;

	for (i = 0; i < dwords; i++)
		ps[i] = cpu_to_le32(ps[i]);
	r = k_exec(index, ps, dwords);
	for (i = 0; i < dwords; i++)
		ps[i] = le32_to_cpu(ps[i]);
	return r;
}

int k_dac_detect(int device)
{
	struct drm_encoder *e = enc(device);
	const struct drm_encoder_helper_funcs *ef = e->helper_private;

	return ef->detect(e, con(device)) == connector_status_connected;
}

void k_mc_stop_resume(void)
{
	struct rv515_mc_save save;

	rv515_mc_stop(rdev, &save);
	rv515_mc_resume(rdev, &save);
}

int k_bad_space(void) { return bad_space; }
uint32_t k_clock(int memory) { return memory ? rdev->clock.default_mclk : rdev->clock.default_sclk; }

/* what the driver does with the clocks when there is no PowerPlayInfo */
void k_pm_paths(void)
{
	int before = model_count, writes = 0, i;

	radeon_atombios_get_power_modes(rdev);
	printf("  power states %d, default state %d, modes %d, voltage type %d (0 = none), sclk %u mclk %u\n",
	       rdev->pm.num_power_states, rdev->pm.default_power_state_index,
	       rdev->pm.power_state[0].num_clock_modes, rdev->pm.power_state[0].clock_info[0].voltage.type,
	       rdev->pm.power_state[0].clock_info[0].sclk, rdev->pm.power_state[0].clock_info[0].mclk);
	/* ask for everything the driver could ask for */
	radeon_atom_set_engine_clock(rdev, 65000);
	radeon_atom_set_memory_clock(rdev, 75000);
	radeon_atom_set_voltage(rdev, 1100, SET_VOLTAGE_TYPE_ASIC_VDDC);
	radeon_atom_set_clock_gating(rdev, 1);
	atom_asic_init(rdev->mode_info.atom_context);
	for (i = before; i < model_count; i++)
		writes += model_log[i].type == EV_WRITE;
	printf("  set engine clock, memory clock, voltage, clock gating, ASIC_Init: %d register writes\n", writes);
	printf("  driver reads back engine %u, memory %u (10 kHz)\n",
	       radeon_atom_get_engine_clock(rdev), radeon_atom_get_memory_clock(rdev));
	if (writes || rdev->pm.power_state[0].clock_info[0].voltage.type != VOLTAGE_NONE ||
	    radeon_atom_get_engine_clock(rdev) != rdev->clock.default_sclk ||
	    radeon_atom_get_memory_clock(rdev) != rdev->clock.default_mclk || bad_space)
		kstub_errors++;
}

/* ------------------------------------------------ what the driver made of the data */
void k_dump_setup(void)
{
	struct drm_connector *c;
	struct drm_encoder *e;

	printf("  clocks: reference %u, PLL %u..%u, max pixel %u, default engine %u memory %u (10 kHz)\n",
	       rdev->clock.p1pll.reference_freq, rdev->clock.p1pll.pll_out_min, rdev->clock.p1pll.pll_out_max,
	       rdev->clock.max_pixel_clock, rdev->clock.default_sclk, rdev->clock.default_mclk);
	list_for_each_entry(c, &rdev->ddev.mode_config.connector_list, head) {
		struct radeon_connector *r = to_radeon_connector(c);
		struct radeon_i2c_bus_rec *b = &r->ddc_bus->rec;

		printf("  connector %u: type %s, HPD%d, DDC 0x%x 0x%x 0x%x 0x%x 0x%x 0x%x 0x%x 0x%x masks %x/%x%s\n",
		       r->connector_id, c->connector_type == DRM_MODE_CONNECTOR_DVII ? "DVI-I" : "?", r->hpd.hpd + 1,
		       b->mask_clk_reg, b->mask_data_reg, b->a_clk_reg, b->a_data_reg, b->en_clk_reg,
		       b->en_data_reg, b->y_clk_reg, b->y_data_reg, b->a_clk_mask, b->a_data_mask,
		       b->hw_capable ? " HARDWARE I2C" : "");
		list_for_each_entry(e, &rdev->ddev.mode_config.encoder_list, head)
			if (to_radeon_encoder(e)->devices & r->devices)
				printf("    %s: encoder object 0x%02x, drm type %d\n",
				       to_radeon_encoder(e)->devices == 1 ? "CRT1" : to_radeon_encoder(e)->devices == 0x10 ? "CRT2" :
				       to_radeon_encoder(e)->devices == 8 ? "DFP1" : to_radeon_encoder(e)->devices == 0x200 ? "DFP3" : "?",
				       to_radeon_encoder(e)->encoder_id, e->encoder_type);
	}
}

/* the brief's list, as the driver printed it on the real card */
int k_check_setup(void)
{
	static const struct { int hpd, base; u32 dev[2]; int enc[2]; } want[2] = {
		{ RADEON_HPD_2, 0x7e40, { ATOM_DEVICE_CRT1_SUPPORT, ATOM_DEVICE_DFP3_SUPPORT },
		  { ENCODER_OBJECT_ID_INTERNAL_KLDSCP_DAC1, ENCODER_OBJECT_ID_INTERNAL_LVTM1 } },
		{ RADEON_HPD_1, 0x7e50, { ATOM_DEVICE_CRT2_SUPPORT, ATOM_DEVICE_DFP1_SUPPORT },
		  { ENCODER_OBJECT_ID_INTERNAL_KLDSCP_DAC2, ENCODER_OBJECT_ID_INTERNAL_KLDSCP_TMDS1 } } };
	struct drm_connector *c;
	int n = 0, bad = 0, i;

	list_for_each_entry(c, &rdev->ddev.mode_config.connector_list, head) {
		struct radeon_connector *r = to_radeon_connector(c);
		struct radeon_i2c_bus_rec *b = &r->ddc_bus->rec;

		if (n >= 2)
			return 100;
		bad += c->connector_type != DRM_MODE_CONNECTOR_DVII || r->hpd.hpd != want[n].hpd;
		bad += b->mask_clk_reg != want[n].base || b->mask_data_reg != want[n].base;
		bad += b->a_clk_reg != want[n].base + 4 || b->a_data_reg != want[n].base + 4;
		bad += b->en_clk_reg != want[n].base + 8 || b->en_data_reg != want[n].base + 8;
		bad += b->y_clk_reg != want[n].base + 12 || b->y_data_reg != want[n].base + 12;
		bad += b->mask_clk_mask != 1 || b->mask_data_mask != 0x100 || b->hw_capable || !b->valid;
		bad += r->devices != (want[n].dev[0] | want[n].dev[1]);
		for (i = 0; i < 2; i++)
			bad += to_radeon_encoder(enc(ffs(want[n].dev[i]) - 1))->encoder_id != want[n].enc[i];
		n++;
	}
	bad += n != 2 || nrecs != 2;
	bad += rdev->clock.p1pll.reference_freq != 2700 || rdev->clock.p1pll.pll_out_min != 64800 ||
	       rdev->clock.p1pll.pll_out_max != 110000;
	return bad;
}
