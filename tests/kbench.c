/* kbench.c: what does the kernel cost? system calls, switching between programs, starting programs, fresh memory, file reading. Best of 5 rounds, microseconds each. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <sys/wait.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e6 + t.tv_nsec / 1e3; }
#define BEST(name, n, code) do { double best_ = 1e18; for (int r = 0; r < 5; r++) { double t = now(); for (long i = 0; i < (n); i++) { code; } t = (now() - t) / (n); if (t < best_) best_ = t; } printf("%-28s %9.3f us\n", name, best_); fflush(stdout); } while (0)
int main(void) {
    static char buf[65536]; int a[2], b[2], f; char c = 0; pipe(a); pipe(b);
    BEST("system call", 30000, syscall(SYS_getppid));
    f = open("/dev/zero", O_RDONLY); BEST("read 1 byte", 20000, read(f, buf, 1)); BEST("read 64 KB of zeros", 1000, read(f, buf, 65536));
    pid_t p = fork(); if (!p) { while (read(a[0], &c, 1) == 1) write(b[1], &c, 1); _exit(0); }
    BEST("there and back to a program", 200, write(a[1], &c, 1); read(b[0], &c, 1));
    BEST("new 1 MB of memory", 20, char *m = mmap(0, 1 << 20, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); for (int k = 0; k < 1 << 20; k += 4096) m[k] = 1; munmap(m, 1 << 20));
    BEST("copy of a program (fork)", 20, pid_t q = fork(); if (!q) _exit(0); waitpid(q, 0, 0));
    BEST("start a program", 8, pid_t q = fork(); if (!q) { execl("/bin/true", "true", (char *)0); _exit(1); } waitpid(q, 0, 0));
    kill(p, 9); return 0; }
