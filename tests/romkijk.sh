#!/bin/bash
# romkijk.sh: does our look at the card's ROM (radeon_pmac_bios_available in src/patch_radeon.py) let the right cards through? The function itself, compiled for this PC with made-up cards. Two seconds.
cd "$(dirname "$0")/.."; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 -I - > $T/f.c <<'P'
import re
s = open('src/patch_radeon.py').read(); a = s.index('static const struct firmware *radeon_pmac_request_bios'); b = s.index('static bool radeon_pmac_read_bios'); c = s.index('bool radeon_pmac_bios_available(struct pci_dev *pdev, enum radeon_family family)\n{\n\tconst'); d = s.index('#else\nstatic bool radeon_pmac_read_bios')
print((s[a:b] + s[c:d]).replace('\\\\n', '\\n'))
P
cat > $T/t.c <<'C'
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
typedef uint16_t u16; typedef size_t sz; enum radeon_family { CHIP_RS600, CHIP_R580, CHIP_R600, CHIP_JUNIPER };
#define __iomem
#define PCI_COMMAND 4
#define PCI_COMMAND_MEMORY 2
#define machine_is(x) 1
#define dev_info(...) (void)0
#define dev_warn(...) (void)0
#define strscpy(a, b) snprintf(a, sizeof(a), "%s", b)
struct firmware { size_t size; const uint8_t *data; };
struct pci_dev { int vendor, device, dev; u16 cmd; int kind; /* 0 no ROM, 1 Open Firmware, 2 PC BIOS */ };
static int on, off; static const char *files; static char got[64]; static uint8_t rom[0x8000], ff[0x8000];
static int firmware_request_nowarn(const struct firmware **fw, const char *n, int *d) { static struct firmware f = { sizeof(rom), rom }; (void)d;
	if (!strstr(files, n)) return -2; *fw = &f; strcpy(got, n); return 0; }
static void release_firmware(const struct firmware *f) { (void)f; }
static int pci_read_config_word(struct pci_dev *p, int r, u16 *v) { (void)r; *v = p->cmd; return 0; }
static int pci_enable_device(struct pci_dev *p) { on++; p->cmd |= 2; return 0; }
static void pci_disable_device(struct pci_dev *p) { (void)p; off++; }
static void *pci_map_rom(struct pci_dev *p, size_t *s) { *s = sizeof(rom); if (!p->kind) return 0; rom[0x18 + 0x14 + 0x100 - 0x18] = p->kind == 1; return p->cmd & 2 ? rom : ff; }
static void pci_unmap_rom(struct pci_dev *p, void *r) { (void)p; (void)r; }
static int readb(const uint8_t *p) { return *p; }
static u16 readw(const uint8_t *p) { return p[0] | p[1] << 8; }
#include "f.c"
static int bad; static void t(const char *w, int dev, int fam, int kind, int cmd, const char *f, int want, const char *file, int wake) { struct pci_dev p = { 0x1002, dev, 0, cmd, kind }; files = f; on = off = 0; got[0] = 0;
	int r = radeon_pmac_bios_available(&p, fam); int ok = r == want && !strcmp(got, file) && on == wake && off == wake; bad += !ok; printf("%s %s: %s, file \"%s\", switched on %d times\n", ok ? "ok   " : "WRONG", w, r ? "driven" : "left alone", got, on); }
int main(void) { memset(ff, 255, sizeof(ff)); rom[0] = 0x55; rom[1] = 0xaa; rom[0x19] = 1; rom[0x49] = 2; memcpy(rom + 0x204, "ATOM", 4);
	const char *own = "radeon/vbios-1002-7244.bin", *plain = "radeon/vbios.bin", *both = "radeon/vbios-1002-68b8.bin radeon/vbios.bin";
	t("X1900, our free BIOS", 0x7244, CHIP_R580, 1, 2, own, 1, own, 0); t("X1900, plain file", 0x7249, CHIP_R580, 1, 2, plain, 1, plain, 0); t("X1900, no file", 0x7249, CHIP_R580, 1, 2, "", 0, "", 0);
	t("X1950, no file, not started by the firmware", 0x7244, CHIP_R580, 1, 0, "", 0, "", 1); t("HD 5770, never started", 0x68b8, CHIP_JUNIPER, 2, 0, "", 1, "", 1); t("HD 5770, started", 0x68b8, CHIP_JUNIPER, 2, 2, "", 1, "", 0);
	t("HD 5770 beside a plain file", 0x68b8, CHIP_JUNIPER, 2, 0, plain, 1, "", 1); t("HD 5770, a file of its own", 0x68b8, CHIP_JUNIPER, 2, 0, both, 1, "radeon/vbios-1002-68b8.bin", 0); t("HD card without a ROM", 0x68b8, CHIP_JUNIPER, 0, 0, plain, 0, "", 1); return bad; }
C
gcc -Wall -Wno-unused -Wno-pointer-sign -Wno-misleading-indentation -o $T/t $T/t.c -I$T && $T/t && echo "all good"
