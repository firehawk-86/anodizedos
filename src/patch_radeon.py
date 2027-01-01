#!/usr/bin/env python3
"""radeon on Power Macs: take the ATOM BIOS from a firmware file, and never
kill the firmware console when there is none."""
import sys,os
d=sys.argv[1]
def edit(f,pairs):
    p=os.path.join(d,f); s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    open(p,'w').write(s)

edit('radeon.h',[('bool radeon_get_bios(struct radeon_device *rdev);\n',
'bool radeon_get_bios(struct radeon_device *rdev);\nbool radeon_pmac_bios_available(struct pci_dev *pdev, enum radeon_family family);\n')])

edit('radeon_bios.c',[
('#include <linux/acpi.h>\n','#include <linux/acpi.h>\n#include <linux/firmware.h>\n'),
('#include "atom.h"\n','#ifdef CONFIG_PPC_PMAC\n#include <asm/machdep.h>\n#endif\n\n#include "atom.h"\n'),
('bool radeon_get_bios(struct radeon_device *rdev)\n{\n','''#ifdef CONFIG_PPC_PMAC
/*
 * Mac edition cards carry Open Firmware code instead of an ATOM BIOS, but
 * the driver cannot do anything on R5xx and later without its tables. Allow
 * to provide the image of the PC card with the same chip as a file:
 * radeon/vbios-<vendor>-<device>.bin, or radeon/vbios.bin.
 *
 * The name without numbers is for a Mac with one card, of the X1000 family.
 * R600 and later come with a PC BIOS in their own ROM and never get that file:
 * it could be the image of another card in the same Mac.
 */
static const struct firmware *radeon_pmac_request_bios(struct pci_dev *pdev,
						       enum radeon_family family)
{
	const struct firmware *fw;
	char name[40];
	u16 hdr;

	snprintf(name, sizeof(name), "radeon/vbios-%04x-%04x.bin",
		 pdev->vendor, pdev->device);
	if (firmware_request_nowarn(&fw, name, &pdev->dev)) {
		if (family >= CHIP_R600)
			return NULL;
		strscpy(name, "radeon/vbios.bin");
		if (firmware_request_nowarn(&fw, name, &pdev->dev))
			return NULL;
	}

	if (fw->size < 0x4000 || fw->data[0] != 0x55 || fw->data[1] != 0xaa)
		goto invalid;
	hdr = fw->data[0x48] | (fw->data[0x49] << 8);
	if (hdr + 8 > fw->size || memcmp(fw->data + hdr + 4, "ATOM", 4))
		goto invalid;

	dev_info(&pdev->dev, "using ATOM BIOS from file %s (%zu bytes)\\n", name, fw->size);
	return fw;

invalid:
	dev_warn(&pdev->dev, "%s is not an ATOM BIOS image\\n", name);
	release_firmware(fw);
	return NULL;
}

static bool radeon_pmac_read_bios(struct radeon_device *rdev)
{
	const struct firmware *fw;

	rdev->bios = NULL;
	if (!machine_is(powermac))
		return false;
	fw = radeon_pmac_request_bios(rdev->pdev, rdev->family);
	if (!fw)
		return false;
	/* ATOM tables may be patched at run time, so keep a private copy */
	rdev->bios = kmemdup(fw->data, fw->size, GFP_KERNEL);
	release_firmware(fw);
	return rdev->bios != NULL;
}

/* Tells before touching the hardware if the card can be driven at all */
bool radeon_pmac_bios_available(struct pci_dev *pdev, enum radeon_family family)
{
	const struct firmware *fw;
	uint8_t __iomem *rom;
	bool x86 = false, woken = false;
	size_t size;
	u16 cmd;

	if (!machine_is(powermac))
		return true;

	fw = radeon_pmac_request_bios(pdev, family);
	if (fw) {
		release_firmware(fw);
		return true;
	}

	/*
	 * Open Firmware does not start a card with a PC ROM: it does not answer
	 * to memory reads yet and its ROM would read as ffff. Switch such a card
	 * on for this look; a card the firmware did start is left as it is.
	 */
	pci_read_config_word(pdev, PCI_COMMAND, &cmd);
	if (!(cmd & PCI_COMMAND_MEMORY)) {
		if (pci_enable_device(pdev))
			return false;
		woken = true;
	}

	rom = pci_map_rom(pdev, &size);
	if (rom) {
		if (size > 0x4a && readb(rom) == 0x55 && readb(rom + 1) == 0xaa) {
			u16 pcir = readw(rom + 0x18);

			x86 = pcir + 0x15 < size && readb(rom + pcir + 0x14) == 0;
		}
		pci_unmap_rom(pdev, rom);
	}
	if (woken)
		pci_disable_device(pdev);
	return x86;
}
#else
static bool radeon_pmac_read_bios(struct radeon_device *rdev)
{
	return false;
}

bool radeon_pmac_bios_available(struct pci_dev *pdev, enum radeon_family family)
{
	return true;
}
#endif

bool radeon_get_bios(struct radeon_device *rdev)
{
'''),
('	r = radeon_atrm_get_bios(rdev);\n	if (!r)\n		r = radeon_acpi_vfct_bios(rdev);',
 '	r = radeon_pmac_read_bios(rdev);\n	if (!r)\n		r = radeon_atrm_get_bios(rdev);\n	if (!r)\n		r = radeon_acpi_vfct_bios(rdev);'),
])

edit('radeon_drv.c',[('	/* Get rid of things like offb */\n','''	/*
	 * AVIVO and later need an ATOM BIOS. Find out before the firmware's
	 * framebuffer is gone; otherwise the screen stays black.
	 */
	if ((flags & RADEON_FAMILY_MASK) >= CHIP_RS600 &&
	    !radeon_pmac_bios_available(pdev, flags & RADEON_FAMILY_MASK)) {
		dev_info(dev, "no ATOM BIOS on this Mac card and none in /lib/firmware/radeon, keeping the firmware framebuffer\\n");
		return -ENODEV;
	}

	/* Get rid of things like offb */
''')])

# R5xx has no byte swapper in the display engine. The fbdev buffer gets a swapping surface, but dumb buffers
# (Plymouth, plain mode setting) did not, so their colours came out swapped on big-endian machines.
edit('radeon_gem.c',[('''				     RADEON_GEM_DOMAIN_VRAM, 0,
				     false, &gobj);
	if (r)
		return -ENOMEM;

	r = drm_gem_handle_create(file_priv, gobj, &handle);''','''				     RADEON_GEM_DOMAIN_VRAM, 0,
				     false, &gobj);
	if (r)
		return -ENOMEM;

#ifdef __BIG_ENDIAN
	if (rdev->family < CHIP_R600 && (args->bpp == 32 || args->bpp == 16)) {
		u32 swap = args->bpp == 32 ? RADEON_TILING_SWAP_32BIT : RADEON_TILING_SWAP_16BIT;

		if (radeon_bo_set_tiling_flags(gem_to_radeon_bo(gobj),
					       swap | RADEON_TILING_SURFACE, args->pitch))
			dev_warn(rdev->dev, "no byte swapping for dumb buffer\\n");
	}
#endif

	r = drm_gem_handle_create(file_priv, gobj, &handle);''')])
