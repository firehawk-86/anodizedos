// SPDX-License-Identifier: GPL-2.0
/* k2kijk: READ ONLY, documented registers only (an unknown address can stop a G5), look at the feature registers of the K2/Shasta chip (is the SATA part powered?) and at the registers of the SATA ports. Refuses to stay loaded. */
#include <linux/module.h>
#include <linux/pci.h>
#include <linux/io.h>
#include <linux/of.h>

static int __init k2kijk_init(void)
{
	struct pci_dev *m = pci_get_device(0x106b, 0x004f, NULL), *s = pci_get_device(0x1166, 0x0240, NULL);
	void __iomem *r;
	int i, p;

	if (m && (r = ioremap(pci_resource_start(m, 0), 0x100))) {
		for (i = 0x24; i <= 0x40; i += 4)
			pr_info("k2kijk: mac-io %pa+%02x = %08x\n", &m->resource[0].start, i, in_le32(r + i));
		iounmap(r);
	}
	if (s && (r = ioremap(pci_resource_start(s, 5), 0x2000))) {
		for (p = 0; p < 4; p++)
			pr_info("k2kijk: port %d SStatus %08x SError %08x SControl %08x SICR1 %08x SICR2 %08x SIM %08x\n", p + 1,
				readl(r + p * 0x100 + 0x40), readl(r + p * 0x100 + 0x44), readl(r + p * 0x100 + 0x48), readl(r + p * 0x100 + 0x80),
				readl(r + p * 0x100 + 0x84), readl(r + p * 0x100 + 0x88));
		iounmap(r);
	}
	pci_dev_put(m); pci_dev_put(s);
	return -EAGAIN;
}
module_init(k2kijk_init);
MODULE_DESCRIPTION("read-only look at the G5's SATA power state");
MODULE_LICENSE("GPL");
