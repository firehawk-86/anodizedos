/* anodizedos-gpufan [status]: let the fan chip on Apple's Radeon X1900 (LM64 at 0x18) follow the temperature.
 *
 * Mac OS sets this chip up itself; without that the fan runs at full speed. The chip then regulates on its own, so it keeps working whatever Linux does.
 * In C because it runs before the login screen: the Python one (src/gpufan/gpufan.py, the same steps) cost 3 s of every start.
 * gelijk.py checks that both give the chip exactly the same orders. */
#include <dirent.h>
#include <fcntl.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/prctl.h>
#include <time.h>
#include <unistd.h>
enum { M = 0x7e60, A = 0x7e64, EN = 0x7e68, Y = 0x7e6c, C = 1, D = 0x100, CHIP = 0x18 };   /* I2C pads of the thermal bus */
/* chip temperature in C -> fan duty in percent; the last step is full speed */
static const int CURVE[8][2] = { {0, 28}, {46, 33}, {53, 42}, {59, 53}, {65, 65}, {71, 78}, {77, 90}, {83, 100} };
#ifdef TEST
uint32_t (*rd)(uint32_t); void (*wr)(uint32_t, uint32_t); static void rust(void) {}
#else
static volatile uint32_t *R;
static uint32_t le(uint32_t v) {
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
    return __builtin_bswap32(v);
#else
    return v;
#endif
}
static uint32_t rd(uint32_t r) { uint32_t v = R[r / 4]; __sync_synchronize(); return le(v); }
static void wr(uint32_t r, uint32_t v) { R[r / 4] = le(v); __sync_synchronize(); rd(r); }
static void rust(void) { nanosleep(&(struct timespec){0, 10000}, NULL); }
#endif
static int fout;   /* the chip did not answer */
static void line(uint32_t bit, int high) { uint32_t v = rd(EN); wr(EN, high ? v & ~bit : v | bit); rust(); }   /* open drain: enable means pull low */
static void start(void) { line(D, 1); line(C, 1); line(D, 0); line(C, 0); }
static void stop(void) { line(D, 0); line(C, 1); line(D, 1); }
static int put(int x) {
    for (int i = 7; i >= 0; i--) { line(D, x >> i & 1); line(C, 1); line(C, 0); }
    line(D, 1); line(C, 1); int ack = !(rd(Y) & D); line(C, 0); return ack;
}
static int lees(int r) {
    start(); int ok = put(CHIP << 1) && put(r); start(); ok = ok && put(CHIP << 1 | 1); int v = 0;
    for (int i = 0; i < 8; i++) { line(C, 1); v = v << 1 | !!(rd(Y) & D); line(C, 0); }
    line(C, 1); line(C, 0); stop(); if (!ok) fout = 1; return v;
}
static void schrijf(int r, int v) { start(); int ok = put(CHIP << 1) && put(r) && put(v); stop(); if (!ok) fout = 1; }
#define DOE(x) do { x; if (fout) goto vol; } while (0)
int regel(int status) {   /* 0 good or not this chip, 1 the chip does not answer */
    uint32_t om = rd(M), oa = rd(A), oe = rd(EN); int uit = 0, a, b; fout = 0;
    wr(M, om | C | D); wr(A, oa & ~(C | D)); wr(EN, oe & ~(C | D));
    a = lees(0xfe); if (fout) { uit = 1; goto klaar; }
    if (a != 1) goto klaar;
    b = lees(0xff); if (fout) { uit = 1; goto klaar; }
    if (b != 0x51) goto klaar;
    if (status) {
        int n = lees(0x46) & 0xfc; n |= lees(0x47) << 8; double t = lees(1) + 16; t += lees(0x10) / 256.0; if (fout) { uit = 1; goto klaar; }
        printf("graphics card: %.0f C, %d rpm\n", t, n > 0 && n < 0xfffc ? 5400000 / n : 0); goto klaar;
    }
    int top = 2 * lees(0x4d); if (fout) { uit = 1; goto klaar; }
    DOE(a = lees(0x4a)); DOE(schrijf(0x4a, a | 0x20));           /* unlock the table */
    DOE(schrijf(0x4c, top)); DOE(schrijf(0x4a, 0x30));           /* inverted wiring: this is full speed */
    int w[8][2];
    for (int i = 0; i < 8; i++) {
        w[i][0] = CURVE[i][0] > 16 ? CURVE[i][0] - 16 : 0; w[i][1] = (int)nearbyint(top * CURVE[i][1] / 100.0);
        DOE(schrijf(0x50 + 2 * i, w[i][0])); DOE(schrijf(0x51 + 2 * i, w[i][1]));
    }
    int gelijk = 1;
    for (int i = 0; i < 8; i++) { DOE(a = lees(0x50 + 2 * i)); DOE(b = lees(0x51 + 2 * i)); if (a != w[i][0] || b != w[i][1]) gelijk = 0; }
    if (!gelijk) goto vol;
    DOE(schrijf(0x4f, 3)); DOE(schrijf(0x4a, 0x10)); goto klaar;   /* follow the table */
vol: uit = 1; fout = 0; schrijf(0x4a, 0x20); if (!fout) schrijf(0x4c, 0);   /* back to full speed */
klaar: wr(EN, oe); wr(A, oa); wr(M, om); return uit;
}
#ifndef TEST
static unsigned nr(const char *p, const char *n) { char f[300], b[20] = ""; snprintf(f, sizeof f, "%s/%s", p, n); FILE *h = fopen(f, "r"); if (h) { if (!fgets(b, sizeof b, h)) b[0] = 0; fclose(h); } return strtoul(b, NULL, 16); }
int main(int argc, char **argv) {
    char p[280], f[300]; int gevonden = 0; const char *B = "/sys/bus/pci/devices"; DIR *d = opendir(B); struct dirent *e;
    while (d && !gevonden && (e = readdir(d))) {
        if (e->d_name[0] == '.') continue;
        snprintf(p, sizeof p, "%s/%s", B, e->d_name); unsigned i = nr(p, "device"); gevonden = nr(p, "vendor") == 0x1002 && i >= 0x7240 && i <= 0x7291 && nr(p, "class") >> 16 == 3;
    }
    if (!gevonden) return 0;
    snprintf(f, sizeof f, "%s/resource2", p); int h = open(f, O_RDWR | O_SYNC); if (h < 0) { perror(f); return 1; }
    void *m = mmap(NULL, 0x10000, PROT_READ | PROT_WRITE, MAP_SHARED, h, 0); if (m == MAP_FAILED) { perror("mmap"); return 1; }
    R = m; prctl(PR_SET_TIMERSLACK, 1); int r = regel(argc > 1 && !strcmp(argv[1], "status")); if (r) fprintf(stderr, "fan chip does not answer or did not keep the table\n"); return r;
}
#endif
