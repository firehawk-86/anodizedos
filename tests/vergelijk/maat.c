/* maat.c: the same measurements on Mac OS X 10.5 (PowerPC) and on AnodizedOS.
 * One source for both, only calls that both know (no clock_gettime, no
 * posix_memalign: Leopard has neither). Each test prints one line:
 *     name <tab> value <tab> unit <tab> hoog|laag     (what is better)
 * cc -O2 -fno-tree-vectorize -mcpu=970 -maltivec maat.c -o maat -lpthread -lm
 * maat TEST FOLDER ; maat vul FOLDER writes the test files (always the same). */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <math.h>
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <sys/time.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/wait.h>
#ifdef __APPLE__
#include <mach/mach.h>
#endif
#ifdef __ALTIVEC__
#include <altivec.h>
#endif

#define KORT 1.5		/* seconds a test runs at least */
#define MB (1024 * 1024)

static double nu(void) { struct timeval t; gettimeofday(&t, 0); return t.tv_sec + t.tv_usec / 1e6; }
static void uit(const char *n, double v, const char *e, const char *b) { printf("%s\t%.3f\t%s\t%s\n", n, v, e, b); fflush(stdout); }
static void stop(const char *w) { fprintf(stderr, "maat: %s: %s\n", w, strerror(errno)); exit(1); }
static void *ruim(size_t n) { void *p = valloc(n); if (!p) stop("memory"); return p; }

/* numbers that are the same on every system */
static uint32_t toeval(uint32_t *s) { uint32_t x = *s; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return *s = x; }

/* ---- whole numbers: SHA-256, own code, so no library plays a part ---- */
static const uint32_t K[64] = {
0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define R(x, n) (((x) >> (n)) | ((x) << (32 - (n))))
static void sha_blok(uint32_t *h, const unsigned char *p)
{
	uint32_t w[64], s[8], a, b; int i;
	for (i = 0; i < 16; i++) w[i] = (uint32_t)p[4*i] << 24 | p[4*i+1] << 16 | p[4*i+2] << 8 | p[4*i+3];
	for (; i < 64; i++) w[i] = w[i-16] + w[i-7] + (R(w[i-15],7) ^ R(w[i-15],18) ^ w[i-15] >> 3) + (R(w[i-2],17) ^ R(w[i-2],19) ^ w[i-2] >> 10);
	memcpy(s, h, 32);
	for (i = 0; i < 64; i++) {
		a = s[7] + (R(s[4],6) ^ R(s[4],11) ^ R(s[4],25)) + ((s[4] & s[5]) ^ (~s[4] & s[6])) + K[i] + w[i];
		b = (R(s[0],2) ^ R(s[0],13) ^ R(s[0],22)) + ((s[0] & s[1]) ^ (s[0] & s[2]) ^ (s[1] & s[2]));
		s[7] = s[6]; s[6] = s[5]; s[5] = s[4]; s[4] = s[3] + a; s[3] = s[2]; s[2] = s[1]; s[1] = s[0]; s[0] = a + b;
	}
	for (i = 0; i < 8; i++) h[i] += s[i];
}
static const uint32_t H0[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
static double geheel(void)	/* MB/s on one processor */
{
	unsigned char *p = ruim(65536); uint32_t h[8]; double t = nu(), d; long n = 0; int i;
	for (i = 0; i < 65536; i++) p[i] = i * 7;
	memcpy(h, H0, 32);
	do { for (i = 0; i < 65536; i += 64) sha_blok(h, p + i); n++; } while ((d = nu() - t) < KORT);
	if (h[0] == 1 && h[1] == 2) puts("");
	free(p); return n / 16.0 / d;
}
static void *geheel_draad(void *v) { *(double *)v = geheel(); return 0; }

/* ---- numbers with a decimal point: five bodies round the sun ---- */
struct lijf { double x, y, z, vx, vy, vz, m; };
static double komma(void)	/* thousand steps a second */
{
	struct lijf b[5]; double t, d; long n = 0; int i, j, k;
	for (i = 0; i < 5; i++) { b[i].x = i * 5.2; b[i].y = i * 1.7 - 1; b[i].z = i * -0.3; b[i].vx = 0.1 * i; b[i].vy = 1.0 / (i + 1); b[i].vz = 0.01 * i; b[i].m = i ? 0.03 : 39.4; }
	t = nu();
	do {
		for (k = 0; k < 2000; k++) {
			for (i = 0; i < 5; i++) for (j = i + 1; j < 5; j++) {
				double dx = b[i].x - b[j].x, dy = b[i].y - b[j].y, dz = b[i].z - b[j].z;
				double r = dx*dx + dy*dy + dz*dz + 0.01, g = 0.001 / (r * sqrt(r));
				b[i].vx -= dx * b[j].m * g; b[i].vy -= dy * b[j].m * g; b[i].vz -= dz * b[j].m * g;
				b[j].vx += dx * b[i].m * g; b[j].vy += dy * b[i].m * g; b[j].vz += dz * b[i].m * g;
			}
			for (i = 0; i < 5; i++) { b[i].x += 0.001 * b[i].vx; b[i].y += 0.001 * b[i].vy; b[i].z += 0.001 * b[i].vz; }
		}
		n += 2000;
	} while ((d = nu() - t) < KORT);
	if (b[0].x == 12345.0) puts("");
	return n / d / 1000;
}

#ifdef __ALTIVEC__
static double altivec(void)	/* million sums (times + plus) a second */
{
	union { vector float v; float f[4]; } u; float *p = ruim(16384); vector float a, m, s0, s1, s2, s3; double t, d; long n = 0; int i, k;
	for (i = 0; i < 4096; i++) p[i] = i * 0.001f;
	for (i = 0; i < 4; i++) u.f[i] = 0.999f;
	m = u.v; for (i = 0; i < 4; i++) u.f[i] = 0.0f;
	s0 = s1 = s2 = s3 = u.v; t = nu();
	do {
		for (k = 0; k < 500; k++) for (i = 0; i < 4096; i += 16) {
			a = vec_ld(0, p + i);  s0 = vec_madd(s0, m, a); a = vec_ld(16, p + i); s1 = vec_madd(s1, m, a);
			a = vec_ld(32, p + i); s2 = vec_madd(s2, m, a); a = vec_ld(48, p + i); s3 = vec_madd(s3, m, a);
		}
		n += 500;
	} while ((d = nu() - t) < KORT);
	u.v = vec_add(vec_add(s0, s1), vec_add(s2, s3)); if (u.f[0] == 12345.0f) puts("");
	free(p); return n * 4096.0 * 2 / d / 1e6;
}
#endif

/* ---- the system itself ---- */
static double kopie(void)	/* MB/s, memcpy of the system's own library */
{
	char *a = ruim(32 * MB), *b = ruim(32 * MB); double t, d; long n = 0;
	memset(a, 1, 32 * MB); memset(b, 2, 32 * MB); t = nu();
	do { memcpy(b, a, 32 * MB); a[n & 1023]++; n++; } while ((d = nu() - t) < KORT);
	if (b[5] == 99) puts("");
	free(a); free(b); return n * 32 / d;
}
static double programma(void)	/* ms to start a small program and see it end */
{
	const char *w = access("/bin/true", X_OK) ? "/usr/bin/true" : "/bin/true"; double t = nu(), d; int n = 0, s; pid_t p;
	do { if (!(p = fork())) { execl(w, "true", (char *)0); _exit(127); }
		if (p < 0 || waitpid(p, &s, 0) < 0 || s) stop("starting true");
		n++; } while ((d = nu() - t) < KORT);
	return d / n * 1000;
}
static double wissel(void)	/* microseconds for a message to another program and back */
{
	int a[2], b[2], i; char c = 0; pid_t p; double t, d; long n = 0;
	if (pipe(a) || pipe(b)) stop("pipe");
	if (!(p = fork())) { close(a[1]); close(b[0]); while (read(a[0], &c, 1) == 1 && write(b[1], &c, 1) == 1); _exit(0); }
	close(a[0]); close(b[1]); t = nu();
	do { for (i = 0; i < 1000; i++) if (write(a[1], &c, 1) != 1 || read(b[0], &c, 1) != 1) stop("message"); n += 1000; } while ((d = nu() - t) < KORT);
	close(a[1]); close(b[0]); waitpid(p, &i, 0); return d / n * 1e6;
}

/* ---- files ---- */
#define MAPPEN 40
#define PER 100
static void klein(const char *map)	/* 4000 files of 4 KB: make, look at, read, throw away */
{
	char f[1200], *b = ruim(4096); int i, j, h; struct stat st; double t;
	memset(b, 'a', 4096);
#define NAAM snprintf(f, sizeof f, "%s/klein/%02d/%03d.txt", map, i, j)
#define ALLE for (i = 0; i < MAPPEN; i++) for (j = 0; j < PER; j++)
	snprintf(f, sizeof f, "%s/klein", map); if (mkdir(f, 0755)) stop(f);
	t = nu();
	for (i = 0; i < MAPPEN; i++) { snprintf(f, sizeof f, "%s/klein/%02d", map, i); if (mkdir(f, 0755)) stop(f); }
	ALLE { NAAM; if ((h = open(f, O_CREAT | O_EXCL | O_WRONLY, 0644)) < 0 || write(h, b, 4096) != 4096) stop(f); close(h); }
	uit("bestand-maken", MAPPEN * PER / (nu() - t), "bestanden/s", "hoog"); t = nu();
	ALLE { NAAM; if (stat(f, &st)) stop(f); }
	uit("bestand-bekijken", MAPPEN * PER / (nu() - t), "bestanden/s", "hoog"); t = nu();
	ALLE { NAAM; if ((h = open(f, O_RDONLY)) < 0 || read(h, b, 4096) != 4096) stop(f); close(h); }
	uit("bestand-lezen", MAPPEN * PER / (nu() - t), "bestanden/s", "hoog"); t = nu();
	ALLE { NAAM; if (unlink(f)) stop(f); }
	for (i = 0; i < MAPPEN; i++) { snprintf(f, sizeof f, "%s/klein/%02d", map, i); rmdir(f); }
	uit("bestand-wissen", MAPPEN * PER / (nu() - t), "bestanden/s", "hoog");
	snprintf(f, sizeof f, "%s/klein", map); rmdir(f); free(b);
}
static int bloot(const char *f, int vlag)	/* open past the file cache */
{
	int h;
#ifdef __APPLE__
	h = open(f, vlag, 0644); if (h >= 0) fcntl(h, F_NOCACHE, 1);
#else
	h = open(f, vlag | O_DIRECT, 0644);
#endif
	if (h < 0) stop(f);
	return h;
}
static void schijf(const char *map)	/* the disk itself, past the cache: says how the two SSDs differ */
{
	char f[1200], *b = ruim(4 * MB); int h, i, n = 96; uint32_t s = 4711; double t;
	for (i = 0; i < 4 * MB; i += 4) *(uint32_t *)(b + i) = toeval(&s);
	snprintf(f, sizeof f, "%s/groot.bin", map); h = bloot(f, O_CREAT | O_TRUNC | O_WRONLY); t = nu();
	for (i = 0; i < n; i++) if (write(h, b, 4 * MB) != 4 * MB) stop(f);
#ifdef __APPLE__
	fcntl(h, F_FULLFSYNC);
#else
	fsync(h);
#endif
	uit("schijf-schrijven", n * 4 / (nu() - t), "MB/s", "hoog"); close(h);
	h = bloot(f, O_RDONLY); t = nu();
	for (i = 0; i < n; i++) if (read(h, b, 4 * MB) != 4 * MB) stop(f);
	uit("schijf-lezen", n * 4 / (nu() - t), "MB/s", "hoog"); close(h); unlink(f); free(b);
}
/* the test files for packing: 24 MB of words and 8 MB that cannot be packed */
static void vul(const char *map)
{
	char f[1200], w[64]; int i, k; uint32_t s = 20261230, x; FILE *u;
	for (i = 0; i < 48; i++) {
		size_t n = 0; snprintf(f, sizeof f, "%s/tekst%02d.txt", map, i); if (!(u = fopen(f, "wb"))) stop(f);
		while (n < 512 * 1024) { x = toeval(&s); x = (x >> 8) % (1 + (x & 0xff) * 12); k = 0;
			do { w[k++] = "etaoinshrdlucmfw"[x & 15]; x >>= 4; } while (x);
			w[k++] = (toeval(&s) & 15) ? ' ' : '\n'; fwrite(w, 1, k, u); n += k; }
		fclose(u);
	}
	for (i = 0; i < 8; i++) {
		snprintf(f, sizeof f, "%s/ruis%02d.bin", map, i); if (!(u = fopen(f, "wb"))) stop(f);
		for (k = 0; k < 256 * 1024; k++) { x = toeval(&s); w[0] = x >> 24; w[1] = x >> 16; w[2] = x >> 8; w[3] = x; fwrite(w, 1, 4, u); }
		fclose(u);
	}
}

/* ---- how much memory is left for the user's own programs ----
 * The counters of the two systems do not mean the same, so ask the system
 * itself: helpers take memory in steps of 16 MB and fill it, until the system
 * starts to move memory to the disk (more than 32 MB) or nearly nothing is
 * left. Then everything is given back at once. */
static double weggezet(void)	/* MB moved to the disk since the start */
{
#ifdef __APPLE__
	vm_statistics_data_t v; mach_msg_type_number_t n = HOST_VM_INFO_COUNT;
	if (host_statistics(mach_host_self(), HOST_VM_INFO, (host_info_t)&v, &n)) return 0;
	return v.pageouts * (double)getpagesize() / MB;
#else
	char r[200]; double v = 0; FILE *f = fopen("/proc/vmstat", "r"); if (!f) return 0;
	while (fgets(r, sizeof r, f)) if (!strncmp(r, "pswpout ", 8)) v = atof(r + 8);
	fclose(f); return v * getpagesize() / MB;
#endif
}
static double over(void)	/* MB the system says it can still give */
{
#ifdef __APPLE__
	vm_statistics_data_t v; mach_msg_type_number_t n = HOST_VM_INFO_COUNT;
	if (host_statistics(mach_host_self(), HOST_VM_INFO, (host_info_t)&v, &n)) return 1e9;
	return (v.free_count + v.inactive_count) * (double)getpagesize() / MB;
#else
	char r[200]; double v = 1e9; FILE *f = fopen("/proc/meminfo", "r"); if (!f) return v;
	while (fgets(r, sizeof r, f)) if (!strncmp(r, "MemAvailable:", 13)) v = atof(r + 13) / 1024;
	fclose(f); return v;
#endif
}
static void greep(void)
{
	int naar[16][2], terug[16][2], i, j, n = 0, k = 0, vol = 0; pid_t p[16]; double b = weggezet(); char c; long mb = 0;
	signal(SIGPIPE, SIG_IGN);
	while (!vol && k < 16) {
		if (pipe(naar[k]) || pipe(terug[k])) break;
		if (!(p[k] = fork())) {
			uint32_t s = 99 + k; for (i = 0; i <= k; i++) close(naar[i][1]);
			while (read(naar[k][0], &c, 1) == 1) { uint32_t *q = malloc(16 * MB); c = q != 0;
				if (q) for (i = 0; i < 4 * MB; i++) q[i] = toeval(&s);
				if (write(terug[k][1], &c, 1) != 1) break; }
			_exit(0);
		}
		if (p[k] < 0) break;
		close(naar[k][0]); close(terug[k][1]); k++;
		for (j = 0; j < 64; j++) {
			if (over() < 160 || weggezet() - b > 32) { vol = 1; break; }
			if (write(naar[k-1][1], "x", 1) != 1 || read(terug[k-1][0], &c, 1) != 1 || !c) { vol = 1; break; }
			mb += 16;
		}
	}
	for (n = 0; n < k; n++) { kill(p[n], SIGKILL); waitpid(p[n], &i, 0); }
	uit("geheugen-vrij", mb, "MB", "hoog"); uit("geheugen-weggezet", weggezet() - b, "MB", "-");
}

/* ---- at rest: processor and memory ---- */
static void tikken(double *bezig, double *alles)
{
#ifdef __APPLE__
	host_cpu_load_info_data_t c; mach_msg_type_number_t n = HOST_CPU_LOAD_INFO_COUNT; int i;
	*bezig = *alles = 0; if (host_statistics(mach_host_self(), HOST_CPU_LOAD_INFO, (host_info_t)&c, &n)) return;
	for (i = 0; i < CPU_STATE_MAX; i++) { *alles += c.cpu_ticks[i]; if (i != CPU_STATE_IDLE) *bezig += c.cpu_ticks[i]; }
#else
	double v[8] = {0}; int i; FILE *f = fopen("/proc/stat", "r"); *bezig = *alles = 0; if (!f) return;
	if (fscanf(f, "cpu %lf %lf %lf %lf %lf %lf %lf %lf", v, v+1, v+2, v+3, v+4, v+5, v+6, v+7) < 4) stop("/proc/stat");
	fclose(f); for (i = 0; i < 8; i++) { *alles += v[i]; if (i != 3 && i != 4) *bezig += v[i]; }
#endif
}
static void rust(int sec)
{
	double a, b, c, d; tikken(&a, &b); sleep(sec); tikken(&c, &d);
	uit("rust-processor", d > b ? 100 * (c - a) / (d - b) : -1, "%", "laag");
#ifdef __APPLE__
	{ vm_statistics_data_t v; mach_msg_type_number_t n = HOST_VM_INFO_COUNT;
	if (!host_statistics(mach_host_self(), HOST_VM_INFO, (host_info_t)&v, &n)) uit("rust-geheugen", (v.active_count + v.wire_count) * (double)getpagesize() / MB, "MB", "-"); }
#else
	{ char r[200]; double t = 0; FILE *f = fopen("/proc/meminfo", "r"); if (!f) return;
	while (fgets(r, sizeof r, f)) if (!strncmp(r, "MemTotal:", 9)) t = atof(r + 9) / 1024;
	fclose(f); uit("rust-geheugen", t - over(), "MB", "-"); }
#endif
}
/* tijd NAME COMMAND: seconds a command of the system itself takes */
static int tijd(const char *naam, const char *opdracht)
{
	double t = nu(); int s = system(opdracht); if (s) { fprintf(stderr, "maat: %s went wrong (%d)\n", naam, s); return 1; }
	uit(naam, nu() - t, "s", "laag"); return 0;
}

int main(int n, char **a)
{
	const char *w = n > 1 ? a[1] : "", *m = n > 2 ? a[2] : ".";
	if (!strcmp(w, "rekenen")) {
		double r[2]; pthread_t t[2]; int i;
		uit("rekenen-geheel", geheel(), "MB/s", "hoog"); uit("rekenen-komma", komma(), "k/s", "hoog");
#ifdef __ALTIVEC__
		uit("rekenen-altivec", altivec(), "M/s", "hoog");
#endif
		for (i = 0; i < 2; i++) if (pthread_create(&t[i], 0, geheel_draad, &r[i])) stop("thread");
		for (i = 0; i < 2; i++) pthread_join(t[i], 0);
		uit("rekenen-twee", r[0] + r[1], "MB/s", "hoog");
	} else if (!strcmp(w, "systeem")) {
		uit("geheugen-kopie", kopie(), "MB/s", "hoog"); uit("programma-start", programma(), "ms", "laag"); uit("bericht", wissel(), "us", "laag");
	} else if (!strcmp(w, "klein")) klein(m);
	else if (!strcmp(w, "schijf")) schijf(m);
	else if (!strcmp(w, "vul")) vul(m);
	else if (!strcmp(w, "greep")) greep();
	else if (!strcmp(w, "rust")) rust(n > 2 ? atoi(m) : 30);
	else if (!strcmp(w, "tijd") && n == 4) return tijd(m, a[3]);
	else if (!strcmp(w, "proef")) { uint32_t h[8]; unsigned char b[64] = "abc\x80"; b[63] = 24; memcpy(h, H0, 32); sha_blok(h, b); printf("%08x %s\n", h[0], h[0] == 0xba7816bf ? "good" : "WRONG"); return h[0] != 0xba7816bf; }
	else { fprintf(stderr, "maat rekenen|systeem|klein|schijf|vul|greep|proef [FOLDER], maat rust SECONDS, maat tijd NAME COMMAND\n"); return 2; }
	return 0;
}
