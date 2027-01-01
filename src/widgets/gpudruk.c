/* gpudruk.c: how busy an old video card is, for the meter in the bar and for btop. The drivers do not tell it for these cards, but the cards themselves do:
 *   ATI before the HD 2000 (radeon)            bit 31 of RBBM_STATUS is on while any part of the drawing engine is at work;
 *   ATI HD 2000 to HD 6000 (radeon)            the same bit of GRBM_STATUS;
 *   NVIDIA before the GeForce 8 (nouveau)      PGRAPH_STATUS is 0 when the drawing engine has nothing to do (nouveau waits for the same, nv04_gr_idle).
 *                                             Tried on the real 6600 LE (2026-12-27): 0-4 with nothing to do, 95-100 with glxgears without vsync, 35-50 with a film in Cathode.
 * Runs as root because of the card's registers, only reads them. Looks about 50 times a second, never in step with the screen, and writes the percentage to /run/anodizedos-gpu-druk every two seconds. */
#include <dirent.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#define UIT "/run/anodizedos-gpu-druk"
static volatile uint32_t *kaart(const char *m, int n, off_t van) { /* one page of the registers */
    char p[400]; snprintf(p, sizeof p, "%s/resource%d", m, n); int h = open(p, O_RDONLY); if (h < 0) return NULL;
    void *q = mmap(NULL, 4096, PROT_READ, MAP_SHARED, h, van); close(h); return q == MAP_FAILED ? NULL : q; }
static uint32_t om(uint32_t v, int draai) { return draai ? __builtin_bswap32(v) : v; }
int main(void) {
    static const char *const BUS[2] = { "/sys/bus/pci/drivers/radeon", "/sys/bus/pci/drivers/nouveau" }; char m[300], p[400], s[16]; volatile uint32_t *r = NULL; uint32_t bits = 0; int draai = 1;
    for (int nv = 0; nv < 2 && !r; nv++) { DIR *d = opendir(BUS[nv]); struct dirent *e;
        while (d && !r && (e = readdir(d))) { if (!strchr(e->d_name, ':')) continue; snprintf(m, sizeof m, "%s/%.60s", BUS[nv], e->d_name);
            if (!nv) { snprintf(p, sizeof p, "%s/device", m); FILE *f = fopen(p, "r"); if (!f) continue; long id = fgets(s, sizeof s, f) ? strtol(s, NULL, 16) : 0; fclose(f);
                if ((id >= 0x9400 && id <= 0x95ff) || (id >= 0x6700 && id <= 0x677f) || (id >= 0x6840 && id <= 0x68ff)) { /* R600 to Northern Islands: HD 2000 to HD 6000 */
                    if ((r = kaart(m, 2, 0x8000))) { r += 0x10 / 4; bits = 1u << 31; } continue; }
                if (id < 0x4100 || id > 0x72ff || (id >= 0x6600 && id <= 0x6fff)) continue; /* R100 to R580; newer cards have other registers */
                if ((r = kaart(m, 2, 0))) { r += 0xe40 / 4; bits = 1u << 31; } continue; }
            volatile uint32_t *k = kaart(m, 0, 0); if (!k) continue; draai = !k[1]; /* nouveau turns the card to the byte order of a G5, and then this is 0x01000001 */
            unsigned chip = om(k[0], draai) >> 20 & 0x1ff; int aan = om(k[0x200 / 4], draai) >> 12 & 1; munmap((void *)k, 4096); /* the drawing engine has to be on */
            if (!aan || chip < 0x10 || chip > 0x6f || (chip >= 0x50 && chip < 0x60)) continue; /* NV10 to NV4x, and the NV6x that belong to them */
            if ((r = kaart(m, 0, 0x400000))) { r += 0x700 / 4; bits = chip >= 0x40 ? ~0x4000u : ~0u; } }
        if (d) closedir(d); }
    if (!r) return 0;
    int u = open(UIT ".n", O_WRONLY | O_CREAT | O_TRUNC, 0644); if (u < 0) return 1; pwrite(u, "  0\n", 4, 0); rename(UIT ".n", UIT); unsigned z = 1;
    for (;;) { int b = 0; for (int i = 0; i < 100; i++) { b += (om(*r, draai) & bits) != 0; z = z * 1103515245u + 12345; struct timespec t = { 0, 15000000 + (z >> 16) % 10000 * 1000 }; nanosleep(&t, NULL); }
        int n = snprintf(s, sizeof s, "%3d\n", b); pwrite(u, s, n, 0); }
}
