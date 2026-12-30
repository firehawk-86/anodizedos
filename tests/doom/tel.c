/* tel.c: counts pictures of a game with next to no work of its own: the time of every SDL_GL_SwapWindow goes into a file in memory (TEL_FILE, on a tmpfs). LD_PRELOAD.
 * File: 8 bytes with the number of pictures, then one 8-byte time each (ns, CLOCK_MONOTONIC), in the order of this machine. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#define MAX 262144
static uint64_t *t;
__attribute__((constructor)) static void begin(void)
{
	const char *f = getenv("TEL_FILE"); int h; void *m;
	if (!f || (h = open(f, O_RDWR | O_CREAT | O_TRUNC, 0644)) < 0) return;
	if (!ftruncate(h, (MAX + 1) * 8) && (m = mmap(0, (MAX + 1) * 8, PROT_READ | PROT_WRITE, MAP_SHARED, h, 0)) != MAP_FAILED) t = m;
	close(h);
}
void SDL_GL_SwapWindow(void *w)
{
	static void (*echt)(void *); struct timespec n;
	if (!echt) echt = (void (*)(void *))dlsym(RTLD_NEXT, "SDL_GL_SwapWindow");
	echt(w);
	if (t && t[0] < MAX) { clock_gettime(CLOCK_MONOTONIC, &n); t[1 + t[0]] = n.tv_sec * 1000000000ull + n.tv_nsec; t[0]++; }
}
