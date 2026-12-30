/* gemeen.c: the nasty test for the barriers of a lock. Both processors hold an old copy of the data, the lock itself is thrown out of the cache (dcbf), and they arrive at the same lock at nearly the same moment:
 * a processor that reads the data before it really has the lock then reads the old copy. WITHOUT barriers this has to go wrong on a G5 (that is the check of the test), with GLib's locks never.
 * gemeen [SECONDS per kind]. Build: cc -O2 -mcpu=970 gemeen.c $(pkg-config --cflags --libs glib-2.0) */
#include <glib.h>
#include <stdlib.h>
#include <pthread.h>
#define N 512
typedef union { gint i; gpointer p; GMutex m; char line[128]; } Lock;
typedef union { gint64 v; char line[128]; } Val;
static Lock l[N] __attribute__ ((aligned (128))); static Val a[N] __attribute__ ((aligned (128))), b[N] __attribute__ ((aligned (128)));
static int kind, stop, halt; static gint64 bad[2], runs[2]; static pthread_barrier_t bar; static volatile guint64 t0;
static inline guint64 tb (void) { guint64 v; __asm__ volatile ("mftb %0" : "=r" (v)); return v; }
static inline void lock (Lock *x) { switch (kind) { case 0: while (__atomic_fetch_or (&x->i, 8, __ATOMIC_RELAXED) & 8) ; break; case 1: while (__atomic_fetch_or (&x->i, 8, __ATOMIC_ACQUIRE) & 8) ; break; case 2: g_bit_lock (&x->i, 3); break; case 3: g_pointer_bit_lock (&x->p, 1); break; case 4: g_mutex_lock (&x->m); break; } }
static inline void unlock (Lock *x) { switch (kind) { case 0: __atomic_fetch_and (&x->i, ~8, __ATOMIC_RELAXED); break; case 1: __atomic_fetch_and (&x->i, ~8, __ATOMIC_RELEASE); break; case 2: g_bit_unlock (&x->i, 3); break; case 3: g_pointer_bit_unlock (&x->p, 1); break; case 4: g_mutex_unlock (&x->m); break; } }
static gpointer work (gpointer n) { int me = GPOINTER_TO_INT (n); guint x = me * 7919 + 1; gint64 s = 0;
  while (1) { for (int i = 0; i < N; i++) { s += a[i].v + b[i].v; if (me == 0) __asm__ volatile ("dcbf 0,%0" :: "r" (&l[i])); } __asm__ volatile ("" :: "r" (s));
    if (me == 0) { t0 = tb () + 400; halt = __atomic_load_n (&stop, __ATOMIC_SEQ_CST); } pthread_barrier_wait (&bar); if (halt) return NULL;   /* one decides for both */ pthread_barrier_wait (&bar);
    for (int i = 0; i < N; i++) { x = x * 1103515245 + 12345; __asm__ volatile ("" :: "r" (a[i].v + b[i].v)); guint64 w = t0 + (guint64) i * 40; if (me == 0) __asm__ volatile ("dcbf 0,%0; sync" :: "r" (&l[i])); while (tb () < w) ;   /* both have an old copy; the clock of the processors runs alike: 40 ticks = 1.2 us */
      for (int k = (x >> 16) & 127; k; k--) __asm__ volatile ("nop");
      lock (&l[i]); gint64 u = a[i].v, v = b[i].v; if (u != v) bad[me]++; a[i].v = u + 1; b[i].v = v + 1; unlock (&l[i]); }
    runs[me]++; pthread_barrier_wait (&bar); } }
int main (int argc, char **argv) { int S = argc > 1 ? atoi (argv[1]) : 6, wrong = 0; const char *K[] = { "WITHOUT barriers (has to go wrong)", "with barriers, by hand", "g_bit_lock", "g_pointer_bit_lock", "g_mutex_lock" };
  for (kind = 0; kind < 5; kind++) { GThread *t[2]; gint64 lost = 0; stop = halt = 0; bad[0] = bad[1] = runs[0] = runs[1] = 0; for (int i = 0; i < N; i++) { a[i].v = b[i].v = 0; l[i].p = NULL; } pthread_barrier_init (&bar, NULL, 2);
    for (int i = 0; i < 2; i++) t[i] = g_thread_new ("w", work, GINT_TO_POINTER (i)); g_usleep (S * 1000000); __atomic_store_n (&stop, 1, __ATOMIC_SEQ_CST); 
    for (int i = 0; i < 2; i++) g_thread_join (t[i]); for (int i = 0; i < N; i++) lost += 2 * (runs[0] + runs[1]) - a[i].v - b[i].v;
    int w = bad[0] + bad[1] + lost != 0; wrong += w != (kind == 0); g_print ("%-36s %10" G_GINT64_FORMAT " times: old value seen %" G_GINT64_FORMAT ", lost %" G_GINT64_FORMAT " -> %s\n", K[kind], (runs[0] + runs[1]) * N, bad[0] + bad[1], lost, kind ? (w ? "WRONG" : "good") : (w ? "the test sees it" : "THE TEST SEES NOTHING")); }
  return wrong; }
