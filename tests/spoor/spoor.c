/* spoor.c: LD_PRELOAD library that writes a time stamp for every file a program opens and every CSS/icon file GTK asks GLib for; shows what a start-up is waiting for. SPOOR=log file; only the first process is followed. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/syscall.h>
static int fd = -2; static double t0;
static double nu(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static void log_(const char *w, const char *p)
{
	char b[600]; int n;
	if (fd == -2) { const char *l = getenv("SPOOR"); fd = l ? (int)syscall(SYS_openat, AT_FDCWD, l, O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC, 0644) : -1; t0 = nu(); }
	if (fd < 0 || !p) return;
	n = snprintf(b, sizeof b, "%8.1f %d %s %.480s\n", nu() - t0, (int)syscall(SYS_gettid), w, p); if (write(fd, b, n) < 0) return;
}
#define MODE mode_t m = 0; if (f & (O_CREAT | O_TMPFILE)) { va_list a; va_start(a, f); m = va_arg(a, int); va_end(a); }
int open(const char *p, int f, ...) { static int (*r)(const char *, int, ...); MODE if (!r) r = dlsym(RTLD_NEXT, "open"); log_("open", p); return r(p, f, m); }
int open64(const char *p, int f, ...) { static int (*r)(const char *, int, ...); MODE if (!r) r = dlsym(RTLD_NEXT, "open64"); log_("open", p); return r(p, f, m); }
int openat(int d, const char *p, int f, ...) { static int (*r)(int, const char *, int, ...); MODE if (!r) r = dlsym(RTLD_NEXT, "openat"); log_("open", p); return r(d, p, f, m); }
FILE *fopen(const char *p, const char *o) { static FILE *(*r)(const char *, const char *); if (!r) r = dlsym(RTLD_NEXT, "fopen"); log_("fopen", p); return r(p, o); }
FILE *fopen64(const char *p, const char *o) { static FILE *(*r)(const char *, const char *); if (!r) r = dlsym(RTLD_NEXT, "fopen64"); log_("fopen", p); return r(p, o); }
void *opendir(const char *p) { static void *(*r)(const char *); if (!r) r = dlsym(RTLD_NEXT, "opendir"); log_("dir", p); return r(p); }
extern char *g_file_get_uri(void *) __attribute__((weak));
void *g_file_load_bytes(void *g, void *c, char **e, void **er) { static void *(*r)(void *, void *, char **, void **); if (!r) r = dlsym(RTLD_NEXT, "g_file_load_bytes"); if (g_file_get_uri) log_("css>", g_file_get_uri(g)); return r(g, c, e, er); }
void *g_resources_lookup_data(const char *p, int f, void **e) { static void *(*r)(const char *, int, void **); if (!r) r = dlsym(RTLD_NEXT, "g_resources_lookup_data"); log_("resource", p); return r(p, f, e); }
void *g_mapped_file_new(const char *p, int w, void **e) { static void *(*r)(const char *, int, void **); if (!r) r = dlsym(RTLD_NEXT, "g_mapped_file_new"); log_("map", p); return r(p, w, e); }
