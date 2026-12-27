/*
 * x1900-test: a stand-in for a Radeon X1900 (1002:7244), for driver tests only.
 * Models what the Linux radeon driver touches at start-up: registers, HDP
 * surface byte swapping, PCIe GART, command ring (type 0 packets, DMA copy),
 * fences, vblank, DDC and scanout. It draws no 3D: draw packets are counted.
 * Written from the register descriptions in the kernel driver, so it proves
 * driver logic and byte order, not the behaviour of the real chip.
 * GPL-2.0-or-later
 */
#include "qemu/osdep.h"
#include "qemu/timer.h"
#include "qemu/units.h"
#include "qemu/bswap.h"
#include "qemu/module.h"
#include "qapi/error.h"
#include "hw/pci/pci_device.h"
#include "hw/core/qdev-properties.h"
#include "hw/i2c/bitbang_i2c.h"
#include "hw/display/i2c-ddc.h"
#include "ui/console.h"
#include "ui/surface.h"
#include "qom/object.h"

#define TYPE_X1900 "x1900-test"
OBJECT_DECLARE_SIMPLE_TYPE(X1900State, X1900)
#define NSURF 9
typedef struct { X1900State *s; MemoryRegion mr; uint64_t lo; int swap; bool on; } Surf;
struct X1900State {
    PCIDevice pci;
    MemoryRegion vram, aper, mm, io;
    uint8_t *vp;
    uint64_t vsize;
    uint32_t r[0x4000], mc[0x10000], pll[64], pcie[256];
    Surf surf[NSURF];
    QemuConsole *con;
    bitbang_i2c_interface bb;
    I2CDDCState ddc;
    QEMUTimer vbl;
    uint32_t istat, rptr, frame, w, h, fmt;
    bool vpend;
    uint64_t draws, p3, badaddr, swapw;
};
#define R(a) s->r[(a) >> 2]
#define SAY(...) do { fprintf(stderr, "x1900: " __VA_ARGS__); fputc('\n', stderr); } while (0)

/* ---- GPU view of memory ---- */
static bool gpu_xlate(X1900State *s, uint64_t a, uint64_t *off, bool *vram)
{
    uint64_t vs = (uint64_t)(s->mc[4] & 0xffff) << 16;
    if (a >= vs && a < vs + s->vsize) { *off = a - vs; *vram = true; return true; }
    if ((s->pcie[0x10] & 1) && a >= s->pcie[0x14] && a <= (uint64_t)s->pcie[0x16] + 0xfff) {
        uint64_t t = s->pcie[0x13] - vs + ((a - s->pcie[0x14]) >> 12) * 4;
        uint32_t e;
        if (t + 4 <= s->vsize) {
            e = ldl_le_p(s->vp + t);
            if (e & 0xc) {
                *off = ((uint64_t)(e & 0xfffff0) << 8) | ((uint64_t)(e >> 24) << 32) | (a & 0xfff);
                *vram = false; return true;
            }
        }
    }
    if (s->badaddr++ < 8) { SAY("GPU access to unmapped address %08" PRIx64, a); }
    return false;
}
static void gpu_rw(X1900State *s, uint64_t a, void *buf, uint32_t n, bool wr)
{
    uint8_t *b = buf;
    while (n) {
        uint32_t c = MIN(n, 0x1000 - (a & 0xfff)); uint64_t o; bool v;
        if (gpu_xlate(s, a, &o, &v)) {
            if (v) { if (wr) { memcpy(s->vp + o, b, c); } else { memcpy(b, s->vp + o, c); } }
            else if (wr) { pci_dma_write(&s->pci, o, b, c); } else { pci_dma_read(&s->pci, o, b, c); }
        } else if (!wr) { memset(b, 0, c); }
        a += c; b += c; n -= c;
    }
}
static uint32_t gpu_cmd(X1900State *s, uint64_t a)
{
    uint8_t b[4]; uint32_t v;
    gpu_rw(s, a, b, 4, false); v = ldl_le_p(b);
    return ((R(0x704) >> 16) & 3) == 2 ? bswap32(v) : v;   /* CP_RB_CNTL.BUF_SWAP */
}

/* ---- interrupts ---- */
static void irq(X1900State *s)
{
    bool sw = s->istat & R(0x40) & (1u << 25), d = s->vpend && (R(0x6540) & 1);
    pci_set_irq(&s->pci, sw || d);
}
/* rest-x1900: as on the real card there are no frames without a pixel clock (P1PLL_CNTL 0x450: bit 0 reset, bit 1 power down, bits 20-21 locked) */
static bool pixclk(X1900State *s) { static int was = -1; bool on = !(R(0x450) & 3) && (R(0x6080) & 1); if (on != was) { was = on; SAY("pixel clock %s: 0450 = %08x, 6080 = %08x, frame %u", on ? "RUNS" : "STOPPED", R(0x450), R(0x6080), s->frame); } return on; }
static void vblank(void *o)
{
    X1900State *s = o;
    if (!pixclk(s)) { timer_mod(&s->vbl, qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) + 16666667); return; }
    s->frame++; if (R(0x6540) & 1) { s->vpend = true; }
    irq(s); timer_mod(&s->vbl, qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) + 16666667);
}

/* ---- HDP surfaces: byte swapping for the big-endian processor ---- */
static uint64_t surf_rd(void *o, hwaddr a, unsigned n)
{
    Surf *f = o; uint64_t v = 0;
    for (unsigned k = 0; k < n; k++) { uint64_t p = (f->lo + a + k) ^ f->swap; if (p < f->s->vsize) { v |= (uint64_t)f->s->vp[p] << (8 * k); } }
    return v;
}
static void surf_wr(void *o, hwaddr a, uint64_t v, unsigned n)
{
    Surf *f = o; f->s->swapw++;
    for (unsigned k = 0; k < n; k++) { uint64_t p = (f->lo + a + k) ^ f->swap; if (p < f->s->vsize) { f->s->vp[p] = v >> (8 * k); } }
}
static const MemoryRegionOps surf_ops = { .read = surf_rd, .write = surf_wr, .endianness = DEVICE_LITTLE_ENDIAN,
    .valid = { .min_access_size = 1, .max_access_size = 8, .unaligned = true }, .impl = { .min_access_size = 1, .max_access_size = 8, .unaligned = true } };
static int mmswap(X1900State *s, uint64_t a)
{
    for (int i = 0; i < NSURF; i++) { Surf *f = &s->surf[i]; if (f->on && a >= f->lo && a < f->lo + memory_region_size(&f->mr)) { return f->swap & 3; } }
    return 0;
}
static uint32_t swv(int w, uint32_t v) { return w == 3 ? bswap32(v) : w == 1 ? ((v & 0x00ff00ff) << 8) | ((v >> 8) & 0x00ff00ff) : w == 2 ? (v << 16) | (v >> 16) : v; }
static void surfaces(X1900State *s)
{
    for (int i = 0; i < NSURF; i++) {
        Surf *f = &s->surf[i]; uint32_t inf, c = R(0xb00); uint64_t lo, hi; int sw;
        if (i == 8) { inf = c; lo = 0; hi = s->vsize - 1; } else { inf = R(0xb0c + i * 16); lo = R(0xb04 + i * 16); hi = R(0xb08 + i * 16); if (c & 0x100) { inf = 0; } }
        sw = (inf >> 20) & 3; sw = sw == 2 ? 3 : sw == 1 ? 1 : sw == 3 ? 2 : 0; if (i < 8 && (inf & 0x30000)) { sw |= 0x700; }
        if (f->on) { memory_region_del_subregion(&s->aper, &f->mr); f->on = false; }
        if (sw && hi > lo && lo < s->vsize) {
            f->lo = lo; f->swap = sw; memory_region_set_size(&f->mr, MIN(hi + 1, s->vsize) - lo);
            memory_region_add_subregion_overlap(&s->aper, lo, &f->mr, i == 8 ? 1 : 2); f->on = true;
            SAY("surface %d swaps %s, %08" PRIx64 "-%08" PRIx64, i, sw == 3 ? "32 bit" : "16 bit", lo, hi);
        }
    }
}

/* ---- trace: X1900_TRACE=file writes all 3D register writes and draw packets up to 60 draws ---- */
static FILE *trf; static int trdraws;
static void trace_open(void) { static int once; const char *f; if (!once++ && (f = getenv("X1900_TRACE")) && *f) { trf = fopen(f, "w"); } }

/* ---- command processor ---- */
static void wreg(X1900State *s, uint32_t a, uint32_t v, bool cp);
static uint32_t packet(X1900State *s, uint64_t base, uint32_t mask, uint32_t p, bool ring)
{
    uint32_t h = gpu_cmd(s, base + (uint64_t)(p & mask) * 4), n = ((h >> 16) & 0x3fff) + 1;
    switch (h >> 30) {
    case 0:
        for (uint32_t i = 0; i < n; i++) { wreg(s, ((h & 0x1fff) << 2) + ((h & 0x8000) ? 0 : i * 4), gpu_cmd(s, base + (uint64_t)((p + 1 + i) & mask) * 4), true); }
        return n + 1;
    case 2: return 1;
    case 3: {
        uint32_t op = (h >> 8) & 0xff; s->p3++;
        if (trf && trdraws < 60) { fprintf(trf, "P %02x", op); for (uint32_t i = 0; i < n && i < 40; i++) { fprintf(trf, " %08x", gpu_cmd(s, base + (uint64_t)((p + 1 + i) & mask) * 4)); } fputc('\n', trf); if (op >= 0x28 && op <= 0x36 && op != 0x2f) { trdraws++; } fflush(trf); }
        if (op == 0x28 || op == 0x29 || op == 0x2a || op == 0x34 || op == 0x35 || op == 0x36) { if (s->draws++ == 0 || s->draws % 2000 == 0) { SAY("%" PRIu64 " draw commands, %u frames", s->draws, s->frame); } }
        return n + 1; }
    default: SAY("BAD PACKET %08x at %08" PRIx64 "+%x (byte order wrong?)", h, base, p); return 1;
    }
}
static void ring_run(X1900State *s)
{
    uint32_t mask = (2u << (R(0x704) & 0x3f)) - 1, w = R(0x714) & mask, k = 0; static int once;
    if (!(R(0x740) >> 28)) { return; }
    if (!once++) { SAY("command ring at %08x, %u dwords, swap %u", R(0x700), mask + 1, (R(0x704) >> 16) & 3); }
    while (s->rptr != w && k++ < 4000000) { s->rptr = (s->rptr + packet(s, R(0x700), mask, s->rptr, true)) & mask; }
    if (R(0x70c) && !(R(0x704) & (1u << 27))) { uint8_t b[4]; stl_le_p(b, s->rptr); gpu_rw(s, R(0x70c) & ~3u, b, 4, true); }
}

/* ---- registers ---- */
static uint32_t ddc(X1900State *s)
{
    uint32_t en = R(0x7e48), a = R(0x7e44); int c = !(en & 1) || (a & 1), d = !(en & 0x100) || (a & 0x100);
    bitbang_i2c_set(&s->bb, BITBANG_I2C_SCL, c); d = bitbang_i2c_set(&s->bb, BITBANG_I2C_SDA, d);
    return (c ? 1 : 0) | (d ? 0x100 : 0);
}
static uint32_t rreg(X1900State *s, uint32_t a)
{
    switch (a) {
    case 0x0004: return R(0) & 0x80000000 ? swv(mmswap(s, (R(0) & 0x7fffffff) % s->vsize), ldl_le_p(s->vp + ((R(0) & 0x7fffffff) % s->vsize & ~3ull))) : R(0) >= 8 && R(0) < 0x10000 ? rreg(s, R(0) & ~3u) : 0;
    case 0x000c: return s->pll[R(8) & 0x3f];
    case 0x0034: return s->pcie[R(0x30) & 0xff];
    case 0x0074: { uint32_t i = R(0x70) & 0xffff; return i == 0 ? 2 : s->mc[i]; }
    case 0x0044: return s->istat | (s->vpend ? 1 : 0);
    case 0x00f8: case 0x0108: return s->vsize;
    case 0x0710: return s->rptr;
    case 0x07c0: return 0;
    case 0x0e40: return 0x40;
    case 0x609c: return (qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) / 1000 % 16667) > 16100;
    case 0x0450: case 0x0454: return R(a) & 3 ? R(a) & ~0x300000u : R(a) | 0x300000u;
    case 0x60a0: if (!pixclk(s)) { return 0x081f04d0; } return (qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) / 1000 % 16667) * (s->h + 40) / 16667;
    case 0x60a4: return s->frame;
    case 0x6144: return R(a) & ~4u;
    case 0x6534: return s->vpend ? 0x11001 : 0;
    case 0x7d04: return 2;               /* monitor present on the first DVI port */
    case 0x7e4c: return ddc(s);
    case 0x7e5c: case 0x7e6c: { uint32_t en = R(a - 4), v = R(a - 8); return (!(en & 1) || (v & 1)) | ((!(en & 0x100) || (v & 0x100)) << 8); }
    case 0x7edc: return s->vpend ? 0x10 : 0;
    default: return R(a);
    }
}
static void wreg(X1900State *s, uint32_t a, uint32_t v, bool cp)
{
    if (a >= 0x10000) { return; }
    trace_open(); if (trf && trdraws < 60 && ((a >= 0x1c00 && a < 0x5000) || a == 0x170c || a == 0x1720 || a == 0x0f0)) { fprintf(trf, "%s %04x %08x\n", cp ? "W" : "M", a, v); }
    switch (a) {
    case 0x0004: if (R(0) & 0x80000000) { stl_le_p(s->vp + ((R(0) & 0x7fffffff) % s->vsize & ~3ull), swv(mmswap(s, (R(0) & 0x7fffffff) % s->vsize), v)); } else if (R(0) >= 8) { wreg(s, R(0) & 0xfffc, v, cp); } return;
    case 0x000c: if (R(8) & 0x80) { s->pll[R(8) & 0x3f] = v; } return;
    case 0x0034: s->pcie[R(0x30) & 0xff] = v; return;
    case 0x0074: s->mc[R(0x70) & 0xffff] = v; return;
    case 0x0044: if (v & (1u << 26)) { s->istat |= 1u << 25; } else if (v & (1u << 25)) { s->istat &= ~(1u << 25); } irq(s); return;
    case 0x6534: if (v & 0x10) { s->vpend = false; irq(s); } return;
    case 0x071c: s->rptr = v; return;
    case 0x0728: if (cp) { uint32_t n = v & 0x1fffff; g_autofree uint8_t *b = g_malloc(n + 1); gpu_rw(s, R(0x720), b, n, false); gpu_rw(s, R(0x724), b, n, true); } break;
    case 0x073c: if (cp) { uint32_t p = 0; while (p < (v & 0x7fffff)) { p += packet(s, R(0x738), 0xffffffff, p, false); } } break;
    }
    R(a) = v;
    if (a == 0x714) { ring_run(s); }
    else if (a == 0x40 || a == 0x6540) { irq(s); }
    else if (a >= 0xb00 && a < 0xb80) { surfaces(s); }
    else if (a >= 0x7e44 && a <= 0x7e48) { ddc(s); }
    else if (cp && a >= 0x15e0 && a < 0x1600 && (R(0x770) & (1u << ((a - 0x15e0) >> 2)))) { uint8_t b[4]; stl_le_p(b, v); gpu_rw(s, (R(0x774) & ~31u) + a - 0x15e0, b, 4, true); }
}
static uint64_t mm_rd(void *o, hwaddr a, unsigned n)
{
    X1900State *s = o; static uint32_t last, cnt; uint32_t k = (a & 0xfffc) | ((a & 0xfffc) == 0x74 ? (R(0x70) & 0xffff) << 16 : (a & 0xfffc) == 0xc ? (R(8) & 0x3f) << 16 : 0);
    if (k == last) { if (++cnt == 20000) { SAY("driver keeps polling register %04x (index %x), value %08x", k & 0xffff, k >> 16, rreg(s, k & 0xffff)); } } else { last = k; cnt = 0; }
    return (rreg(s, a & 0xfffc) >> ((a & 3) * 8)) & MAKE_64BIT_MASK(0, n * 8);
}
static void mm_wr(void *o, hwaddr a, uint64_t v, unsigned n)
{
    X1900State *s = o; uint32_t sh = (a & 3) * 8, m = MAKE_64BIT_MASK(0, n * 8) << sh, old = R(a & 0xfffc);
    wreg(s, a & 0xfffc, n == 4 ? v : (old & ~m) | ((v << sh) & m), false);
}
static const MemoryRegionOps mm_ops = { .read = mm_rd, .write = mm_wr, .endianness = DEVICE_LITTLE_ENDIAN, .valid = { .min_access_size = 1, .max_access_size = 4 }, .impl = { .min_access_size = 1, .max_access_size = 4 } };

/* ---- scanout: memory is read as little-endian ARGB, as the display engine does ---- */
static bool scanout(void *o)
{
    X1900State *s = o; uint32_t w = R(0x6584) >> 16, h = R(0x6584) & 0xffff, c = R(0x6104), pitch = R(0x6120) & 0x3fff; int bpp = 1 << (c & 3);
    uint64_t a = R(0x6110) - ((uint64_t)(s->mc[4] & 0xffff) << 16); DisplaySurface *d;
    if (!(R(0x6100) & 1) || !(R(0x6080) & 1) || w < 320 || h < 200 || w > 4096 || h > 4096 || a + (uint64_t)pitch * h * bpp > s->vsize) { return true; }
    if (w != s->w || h != s->h || c != s->fmt) { s->w = w; s->h = h; s->fmt = c; qemu_console_resize(s->con, w, h); SAY("scanout %ux%u, pitch %u, format %08x, at %08" PRIx64 ", blank %x", w, h, pitch, c, a, R(0x6084)); }
    d = qemu_console_surface(s->con);
    for (uint32_t y = 0; y < h; y++) {
        uint32_t *q = (uint32_t *)((uint8_t *)surface_data(d) + y * surface_stride(d)); uint8_t *p = s->vp + a + (uint64_t)y * pitch * bpp;
        for (uint32_t x = 0; x < w; x++) {
            uint32_t v;
            if (bpp == 4) { v = ldl_le_p(p + x * 4); if (c & 0x10000) { v = (v & 0xff00) | ((v >> 16) & 0xff) | ((v & 0xff) << 16); } }
            else if (bpp == 2) { uint32_t t = lduw_le_p(p + x * 2); v = ((t & 0xf800) << 8) | ((t & 0x7e0) << 5) | ((t & 0x1f) << 3); }
            else { v = p[x] * 0x010101; }
            q[x] = v & 0xffffff;
        }
    }
    if (R(0x6400) & 1) {                 /* hardware cursor, premultiplied ARGB */
        uint32_t cw = (R(0x6410) >> 16) + 1, ch = (R(0x6410) & 0xffff) + 1, cx = R(0x6414) >> 16, cy = R(0x6414) & 0xffff; uint64_t ca = R(0x6408) - ((uint64_t)(s->mc[4] & 0xffff) << 16);
        for (uint32_t y = 0; y < ch && cy + y < h && ca + 64 * 64 * 4 <= s->vsize; y++) {
            for (uint32_t x = 0; x < cw && cx + x < w; x++) {
                uint32_t v = ldl_le_p(s->vp + ca + (y * 64 + x) * 4), al = v >> 24, *q = (uint32_t *)((uint8_t *)surface_data(d) + (cy + y) * surface_stride(d)) + cx + x, t = 0;
                for (int k = 0; k < 24; k += 8) { t |= MIN(255, ((v >> k) & 255) + ((*q >> k) & 255) * (255 - al) / 255) << k; }
                *q = t;
            }
        }
    }
    qemu_console_update_full(s->con); return true;
}
static void inval(void *o) { }
static const GraphicHwOps con_ops = { .invalidate = inval, .gfx_update = scanout };

static void x_realize(PCIDevice *dev, Error **errp)
{
    X1900State *s = X1900(dev); I2CBus *bus;
    s->vsize = 128 * MiB;      /* the emulated bridge has a 256 MB window for everything */
    memory_region_init(&s->aper, OBJECT(s), "x1900.aper", s->vsize);
    memory_region_init_ram(&s->vram, OBJECT(s), "x1900.vram", s->vsize, &error_fatal); s->vp = memory_region_get_ram_ptr(&s->vram);
    memory_region_add_subregion(&s->aper, 0, &s->vram);
    for (int i = 0; i < NSURF; i++) { s->surf[i].s = s; memory_region_init_io(&s->surf[i].mr, OBJECT(s), &surf_ops, &s->surf[i], "x1900.surface", s->vsize); }
    memory_region_init_io(&s->mm, OBJECT(s), &mm_ops, s, "x1900.mmio", 0x10000);
    memory_region_init_alias(&s->io, OBJECT(s), "x1900.io", &s->mm, 0, 0x100);
    pci_register_bar(dev, 0, PCI_BASE_ADDRESS_MEM_PREFETCH, &s->aper);
    pci_register_bar(dev, 2, PCI_BASE_ADDRESS_SPACE_MEMORY, &s->mm);
    pci_register_bar(dev, 1, PCI_BASE_ADDRESS_SPACE_IO, &s->io);
    dev->config[PCI_INTERRUPT_PIN] = 1;
    { int c = pci_add_capability(dev, PCI_CAP_ID_EXP, 0, 0x14, errp); if (c < 0) { return; } pci_set_word(dev->config + c + 2, 0x11); }   /* PCI Express, as in the late 2005 G5 */
    pci_set_word(dev->config + PCI_SUBSYSTEM_VENDOR_ID, 0x1002); pci_set_word(dev->config + PCI_SUBSYSTEM_ID, 0x0b12);
    s->con = qemu_graphic_console_create(DEVICE(s), 0, &con_ops, s); s->h = 1;
    bus = i2c_init_bus(DEVICE(s), "x1900.ddc"); bitbang_i2c_init(&s->bb, bus); i2c_slave_set_address(I2C_SLAVE(&s->ddc), 0x50); qdev_realize(DEVICE(&s->ddc), BUS(bus), &error_abort);
    timer_init_ns(&s->vbl, QEMU_CLOCK_VIRTUAL, vblank, s); timer_mod(&s->vbl, qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) + 16666667);
}
static void x_reset(DeviceState *d)
{
    X1900State *s = X1900(d);
    memset(s->r, 0, sizeof(s->r)); memset(s->mc, 0, sizeof(s->mc)); memset(s->pcie, 0, sizeof(s->pcie)); memset(s->pll, 0, sizeof(s->pll));
    s->istat = 0; s->vpend = false; s->rptr = 0; s->mc[8] = 3u << 24;   /* 256 bit memory */
    s->mc[4] = (((s->vsize - 1) >> 16) << 16);
    R(0x450) = R(0x454) = 0x18000; R(0x6080) = 1;                       /* the Mac firmware has switched the screen on */
    surfaces(s);
}
static const Property x_props[] = { DEFINE_EDID_PROPERTIES(X1900State, ddc.edid_info) };
static void x_class(ObjectClass *k, const void *data)
{
    DeviceClass *dc = DEVICE_CLASS(k); PCIDeviceClass *p = PCI_DEVICE_CLASS(k);
    device_class_set_legacy_reset(dc, x_reset); device_class_set_props(dc, x_props); dc->hotpluggable = false; set_bit(DEVICE_CATEGORY_DISPLAY, dc->categories);
    p->class_id = PCI_CLASS_DISPLAY_VGA; p->vendor_id = 0x1002; p->device_id = 0x7244; p->realize = x_realize;
}
static void x_init(Object *o) { object_initialize_child(o, "edid", &X1900(o)->ddc, TYPE_I2CDDC); }
static const TypeInfo x_info = { .name = TYPE_X1900, .parent = TYPE_PCI_DEVICE, .instance_size = sizeof(X1900State), .class_init = x_class, .instance_init = x_init, .interfaces = (const InterfaceInfo[]) { { INTERFACE_CONVENTIONAL_PCI_DEVICE }, { } } };
static void x_reg(void) { type_register_static(&x_info); }
type_init(x_reg)
