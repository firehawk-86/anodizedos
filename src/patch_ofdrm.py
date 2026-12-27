#!/usr/bin/env python3
"""Teach ofdrm about Apple's ATI R5xx (AVIVO) cards, e.g. Radeon X1900 G5 Mac Edition."""
import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)

rep('#define AVIVO_DC_LUTB_WHITE_OFFSET_RED          0x6cd8\n','''#define AVIVO_DC_LUTB_WHITE_OFFSET_RED          0x6cd8

/* Definitions used to switch an AVIVO scanout buffer to true color */
#define AVIVO_CONFIG_MEMSIZE                    0x00f8
#define AVIVO_HDP_FB_LOCATION                   0x0134
#define AVIVO_SURFACE_CNTL                      0x0b00
#define AVIVO_SURFACE_LOWER_BOUND(i)            (0x0b04 + (i) * 16)
#define AVIVO_SURFACE_UPPER_BOUND(i)            (0x0b08 + (i) * 16)
#define AVIVO_SURFACE_INFO(i)                   (0x0b0c + (i) * 16)
#define AVIVO_NUM_SURFACES                      8
#define   AVIVO_NONSURF_AP0_SWP_32BPP           BIT(21)
#define   AVIVO_NONSURF_AP1_SWP_32BPP           BIT(23)
#define AVIVO_D1CRTC_CONTROL                    0x6080
#define   AVIVO_CRTC_EN                         BIT(0)
#define AVIVO_D1GRPH_ENABLE                     0x6100
#define AVIVO_D1GRPH_CONTROL                    0x6104
#define   AVIVO_D1GRPH_CONTROL_DEPTH_32BPP      2
#define AVIVO_D1GRPH_LUT_SEL                    0x6108
#define AVIVO_D1GRPH_PRIMARY_SURFACE_ADDRESS    0x6110
#define AVIVO_D1GRPH_PITCH                      0x6120
#define AVIVO_D1GRPH_X_END                      0x6134
#define AVIVO_D1GRPH_Y_END                      0x6138
#define AVIVO_D1GRPH_UPDATE                     0x6144
#define   AVIVO_D1GRPH_UPDATE_LOCK              BIT(16)
#define AVIVO_D1MODE_PRIORITY_A_CNT             0x6548
#define AVIVO_D1MODE_PRIORITY_B_CNT             0x654c
#define   AVIVO_MODE_PRIORITY_ALWAYS_ON         BIT(20)
#define AVIVO_CRTC_OFFSET                       0x0800
#define AVIVO_MMIO_SIZE                         0x10000

static bool avivo_truecolor = true;
module_param(avivo_truecolor, bool, 0400);
MODULE_PARM_DESC(avivo_truecolor,
		 "Switch Apple-firmware ATI R5xx displays to 32 bpp (default: true)");
''')

# model detection: check the PCI IDs before the generic "ATY," == Mach64 guess
rep('''static enum ofdrm_model display_get_model_of(''','''/*
 * Returns the PCI function's node if it is an AVIVO chip. Depending on the
 * firmware, that is the display node itself or its parent; Apple's cards use
 * "ATY,<name>Parent" with one display node per head below it.
 */
static struct device_node *display_get_avivo_node_of(struct device_node *of_node)
{
	struct device_node *np = of_node_get(of_node);
	int i;

	for (i = 0; np && i < 2; ++i) {
		u32 vendor, device;

		if (!of_property_read_u32(np, "vendor-id", &vendor) &&
		    !of_property_read_u32(np, "device-id", &device)) {
			if (is_avivo(vendor, device))
				return np;
			break;
		}
		np = of_get_next_parent(np);
	}
	of_node_put(np);

	return NULL;
}

static bool display_is_avivo_of(struct device_node *of_node)
{
	struct device_node *np = display_get_avivo_node_of(of_node);

	of_node_put(np);

	return !!np;
}

static enum ofdrm_model display_get_model_of(''')
rep('''	} else if (of_node_name_prefix(of_node, "ATY,")) {
		return OFDRM_MODEL_MACH64;''','''	} else if (of_node_name_prefix(of_node, "ATY,") && display_is_avivo_of(of_node)) {
		/* AVIVO initialized by Apple's Open Firmware */
		model = OFDRM_MODEL_AVIVO;
	} else if (of_node_name_prefix(of_node, "ATY,")) {
		return OFDRM_MODEL_MACH64;''')

# The registers live in BAR 2; BAR 0 is the video memory
rep('''	of_parent = of_get_parent(of_node);
	cmap_base = get_cmap_address_of(odev, of_parent, 0, 0, 0x10000);''','''	if (odev->cmap_base) /* already mapped while setting up the scanout */
		return odev->cmap_base;

	of_parent = of_get_parent(of_node);
	cmap_base = get_cmap_address_of(odev, of_parent, 2, 0, AVIVO_MMIO_SIZE - 1);''')

rep('''static struct ofdrm_device *ofdrm_device_create(struct drm_driver *drv,''','''#if defined(CONFIG_PCI) && defined(CONFIG_PPC_PMAC)
static struct pci_dev *ofdrm_avivo_get_pci_dev(struct device_node *of_node)
{
	struct device_node *np = display_get_avivo_node_of(of_node);
	struct pci_dev *pcidev = NULL;

	if (!np)
		return NULL;
	for_each_pci_dev(pcidev) {
		if (pci_device_to_OF_node(pcidev) == np)
			break; /* keeps the reference */
	}
	of_node_put(np);

	return pcidev;
}

/*
 * Turn on the byte swap of the memory aperture, as big-endian userspace
 * expects, and check that it works. The register window (MM_INDEX/MM_DATA)
 * goes through the same swap, so compare the aperture with itself instead.
 */
static bool ofdrm_avivo_set_big_endian(void __iomem *mmio, void __iomem *fb)
{
	const u32 pattern = 0x11223344;
	u32 saved, seen;

	writel(0, mmio + AVIVO_SURFACE_CNTL);
	(void)readl(mmio + AVIVO_SURFACE_CNTL);
	saved = __raw_readl(fb);
	__raw_writel(pattern, fb);
	mb();
	(void)__raw_readl(fb);
	mb();
	writel(AVIVO_NONSURF_AP0_SWP_32BPP | AVIVO_NONSURF_AP1_SWP_32BPP,
	       mmio + AVIVO_SURFACE_CNTL);
	(void)readl(mmio + AVIVO_SURFACE_CNTL);
	mb();
	seen = __raw_readl(fb);
	__raw_writel(swab32(saved), fb);
	mb();

	return seen == swab32(pattern);
}

/*
 * Apple's firmware leaves the R5xx in an 8-bit palette mode. Without the
 * native driver there is no way to set a mode, but the running mode's pixel
 * format can be changed on the fly. All decisions are based on the values in
 * the hardware registers instead of the device tree.
 */
static int ofdrm_avivo_setup_scanout(struct ofdrm_device *odev, struct device_node *of_node,
				     int width, int height, u64 of_address,
				     resource_size_t *fb_base, int *linebytes,
				     const struct drm_format_info **format)
{
	struct drm_device *dev = &odev->sysfb.dev;
	resource_size_t vram_base, vram_len, regs_base, regs_len;
	void __iomem *mmio, *fb;
	struct pci_dev *pcidev;
	u32 mc_base, memsize, surface, offset, pitch, new_size, tmp;
	unsigned int crtc, c, reg;
	bool found = false, big_endian;

	pcidev = ofdrm_avivo_get_pci_dev(of_node);
	if (!pcidev)
		return -ENODEV;
	vram_base = pci_resource_start(pcidev, 0);
	vram_len = pci_resource_len(pcidev, 0);
	regs_base = pci_resource_start(pcidev, 2);
	regs_len = pci_resource_len(pcidev, 2);
	pci_dev_put(pcidev);

	if (!vram_base || !regs_base || regs_len < AVIVO_MMIO_SIZE)
		return -ENODEV;

	mmio = devm_ioremap(dev->dev, regs_base, AVIVO_MMIO_SIZE);
	if (!mmio)
		return -ENOMEM;

	memsize = readl(mmio + AVIVO_CONFIG_MEMSIZE);
	if (memsize == 0xffffffff || !memsize) {
		drm_warn(dev, "ATI R5xx registers not accessible\\n");
		return -EIO;
	}
	mc_base = (readl(mmio + AVIVO_HDP_FB_LOCATION) & 0xffff) << 16;

	for (c = 0; c < 2; ++c) {
		u32 off = c * AVIVO_CRTC_OFFSET;

		drm_info(dev, "R5xx head %u: crtc=%08x grph=%08x ctl=%08x surf=%08x pitch=%u end=%ux%u\\n",
			 c, readl(mmio + AVIVO_D1CRTC_CONTROL + off),
			 readl(mmio + AVIVO_D1GRPH_ENABLE + off),
			 readl(mmio + AVIVO_D1GRPH_CONTROL + off),
			 readl(mmio + AVIVO_D1GRPH_PRIMARY_SURFACE_ADDRESS + off),
			 readl(mmio + AVIVO_D1GRPH_PITCH + off),
			 readl(mmio + AVIVO_D1GRPH_X_END + off),
			 readl(mmio + AVIVO_D1GRPH_Y_END + off));
	}
	drm_info(dev, "R5xx vram=%pa+%uM mc=%08x surface_cntl=%08x of-address=%llx\\n",
		 &vram_base, memsize >> 20, mc_base,
		 readl(mmio + AVIVO_SURFACE_CNTL), of_address);

	/* Prefer the head that scans out from the firmware's address */
	for (c = 0; c < 2 && !found; ++c) {
		u32 off = c * AVIVO_CRTC_OFFSET;

		if (!(readl(mmio + AVIVO_D1CRTC_CONTROL + off) & AVIVO_CRTC_EN))
			continue;
		surface = readl(mmio + AVIVO_D1GRPH_PRIMARY_SURFACE_ADDRESS + off);
		if (of_address != OF_BAD_ADDR && of_address >= vram_base &&
		    surface - mc_base == of_address - vram_base) {
			crtc = c;
			found = true;
		}
	}
	/* Else take the first one that runs with the firmware's resolution */
	for (c = 0; c < 2 && !found; ++c) {
		u32 off = c * AVIVO_CRTC_OFFSET;

		if ((readl(mmio + AVIVO_D1CRTC_CONTROL + off) & AVIVO_CRTC_EN) &&
		    readl(mmio + AVIVO_D1GRPH_X_END + off) == width &&
		    readl(mmio + AVIVO_D1GRPH_Y_END + off) == height) {
			crtc = c;
			found = true;
		}
	}
	if (!found) {
		drm_warn(dev, "no active R5xx head matches %dx%d\\n", width, height);
		return -ENODEV;
	}

	reg = crtc * AVIVO_CRTC_OFFSET;
	surface = readl(mmio + AVIVO_D1GRPH_PRIMARY_SURFACE_ADDRESS + reg);
	offset = surface - mc_base;
	pitch = ALIGN(width, 64);
	new_size = pitch * 4 * height;

	if (offset >= memsize || new_size > memsize - offset ||
	    offset >= vram_len || new_size > vram_len - offset) {
		drm_warn(dev, "R5xx scanout at %08x does not fit into video memory\\n", offset);
		return -ENOSPC;
	}

	fb = ioremap(vram_base + offset, PAGE_SIZE);
	if (!fb)
		return -ENOMEM;

	/*
	 * Apple's firmware uses a macro-tiled framebuffer and hides that from the
	 * CPU with a surface register. The scanout becomes linear below, so the
	 * CPU's view has to be linear as well.
	 */
	for (c = 0; c < AVIVO_NUM_SURFACES; ++c) {
		drm_info(dev, "R5xx surface %u: %08x-%08x info=%08x\\n", c,
			 readl(mmio + AVIVO_SURFACE_LOWER_BOUND(c)),
			 readl(mmio + AVIVO_SURFACE_UPPER_BOUND(c)),
			 readl(mmio + AVIVO_SURFACE_INFO(c)));
		writel(0, mmio + AVIVO_SURFACE_INFO(c));
		writel(0, mmio + AVIVO_SURFACE_LOWER_BOUND(c));
		writel(0, mmio + AVIVO_SURFACE_UPPER_BOUND(c));
	}

	big_endian = ofdrm_avivo_set_big_endian(mmio, fb);
	iounmap(fb);

	/* The larger buffer may run into the other head's; blank that one */
	c = (crtc ^ 1) * AVIVO_CRTC_OFFSET;
	if (readl(mmio + AVIVO_D1CRTC_CONTROL + c) & AVIVO_CRTC_EN) {
		u32 other = readl(mmio + AVIVO_D1GRPH_PRIMARY_SURFACE_ADDRESS + c);

		if (other >= surface && other - surface < new_size)
			writel(0, mmio + AVIVO_D1GRPH_ENABLE + c);
	}

	/* Scanout needs four times the bandwidth now */
	tmp = readl(mmio + AVIVO_D1MODE_PRIORITY_A_CNT + reg);
	writel(tmp | AVIVO_MODE_PRIORITY_ALWAYS_ON, mmio + AVIVO_D1MODE_PRIORITY_A_CNT + reg);
	tmp = readl(mmio + AVIVO_D1MODE_PRIORITY_B_CNT + reg);
	writel(tmp | AVIVO_MODE_PRIORITY_ALWAYS_ON, mmio + AVIVO_D1MODE_PRIORITY_B_CNT + reg);

	tmp = readl(mmio + AVIVO_D1GRPH_UPDATE + reg);
	writel(tmp | AVIVO_D1GRPH_UPDATE_LOCK, mmio + AVIVO_D1GRPH_UPDATE + reg);
	writel(AVIVO_D1GRPH_CONTROL_DEPTH_32BPP, mmio + AVIVO_D1GRPH_CONTROL + reg);
	writel(pitch, mmio + AVIVO_D1GRPH_PITCH + reg);
	writel(tmp & ~AVIVO_D1GRPH_UPDATE_LOCK, mmio + AVIVO_D1GRPH_UPDATE + reg);

	/* Palette acts as gamma ramp now; both LUTs get the same content */
	for (c = 0; c < 2; ++c) {
		u32 off = c * AVIVO_CRTC_OFFSET;

		writel(0, mmio + AVIVO_DC_LUTA_CONTROL + off);
		writel(0, mmio + AVIVO_DC_LUTA_BLACK_OFFSET_BLUE + off);
		writel(0, mmio + AVIVO_DC_LUTA_BLACK_OFFSET_GREEN + off);
		writel(0, mmio + AVIVO_DC_LUTA_BLACK_OFFSET_RED + off);
		writel(0xffff, mmio + AVIVO_DC_LUTA_WHITE_OFFSET_BLUE + off);
		writel(0xffff, mmio + AVIVO_DC_LUTA_WHITE_OFFSET_GREEN + off);
		writel(0xffff, mmio + AVIVO_DC_LUTA_WHITE_OFFSET_RED + off);
	}
	writel(0, mmio + AVIVO_DC_LUT_RW_MODE);
	writel(0x3f, mmio + AVIVO_DC_LUT_WRITE_EN_MASK);

	odev->cmap_base = mmio;
	for (c = 0; c < OFDRM_GAMMA_LUT_SIZE; ++c)
		odev->funcs->cmap_write(odev, c, c, c, c);

	*fb_base = vram_base + offset;
	*linebytes = pitch * 4;
	*format = drm_format_info(big_endian ? DRM_FORMAT_BGRX8888 : DRM_FORMAT_XRGB8888);

	drm_info(dev, "R5xx head %u switched to 32 bpp, %s-endian aperture\\n",
		 crtc, big_endian ? "big" : "little");

	return 0;
}
#else
static int ofdrm_avivo_setup_scanout(struct ofdrm_device *odev, struct device_node *of_node,
				     int width, int height, u64 of_address,
				     resource_size_t *fb_base, int *linebytes,
				     const struct drm_format_info **format)
{
	return -ENODEV;
}
#endif

static struct ofdrm_device *ofdrm_device_create(struct drm_driver *drv,''')

rep('''	if (check_mul_overflow(linebytes, height, &fb_size)) {
		drm_err(dev, "framebuffer size exceeds maximum\\n");
		return ERR_PTR(-EINVAL);
	}
''','''	address = display_get_address_of(dev, of_node);

	if (model == OFDRM_MODEL_AVIVO && of_node_name_prefix(of_node, "ATY,") &&
	    avivo_truecolor) {
		ret = ofdrm_avivo_setup_scanout(odev, of_node, width, height, address,
						&fb_base, &linebytes, &format);
		if (!ret)
			have_fb_base = true;
		else
			drm_warn(dev, "keeping firmware's %d bpp mode: error %d\\n", depth, ret);
	}

	if (check_mul_overflow(linebytes, height, &fb_size)) {
		drm_err(dev, "framebuffer size exceeds maximum\\n");
		return ERR_PTR(-EINVAL);
	}
''')
rep('''	address = display_get_address_of(dev, of_node);
	if (address != OF_BAD_ADDR) {
		struct resource fb_res''','''	if (have_fb_base) {
		res = NULL; /* fb_base has been read from the hardware */
	} else if (address != OF_BAD_ADDR) {
		struct resource fb_res''')
rep('	bool big_endian;\n	int width, height, depth, linebytes;','	bool big_endian, have_fb_base = false;\n	int width, height, depth, linebytes;')

# Faster screen updates
rep('''	screen_base = devm_ioremap(&pdev->dev, mem->start, resource_size(mem));
''','''	/*
	 * Write-combined: the shadow buffer is only ever copied to the screen,
	 * and a plain mapping is guarded on ppc64 (83 instead of 1051 MB/s on a G5).
	 */
	screen_base = devm_ioremap_wc(&pdev->dev, mem->start, resource_size(mem));
''')
open(p,'w').write(s)
