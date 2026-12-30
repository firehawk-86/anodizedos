/* sloten.c: do the locks of GLib still lock? Several threads change plain variables that only the lock protects; with one missed barrier the sum is wrong, with one missed wake-up it hangs.
 * sloten [THREADS] [SECONDS per kind]. Build: cc -O2 sloten.c $(pkg-config --cflags --libs gobject-2.0). Every line has to say "good". */
#include <glib-object.h>
#include <stdlib.h>
#include <string.h>
typedef struct { gint64 a; char p1[248]; gint64 b; char p2[248]; gint64 c; } Data;   /* on different cache lines on purpose */
static Data d; static GMutex m; static GRecMutex r; static GRWLock w; static GCond cv; static gint bit; static gpointer ptr; static gint stop; static int kind; static gint64 bad;
static GObject *obj; static GQuark q; static GMutex mm; static int turn; static int T;
static void lock (void) { switch (kind) { case 0: g_mutex_lock (&m); break; case 1: g_bit_lock (&bit, 3); break; case 2: g_pointer_bit_lock (&ptr, 1); break; case 3: g_rec_mutex_lock (&r); break; case 4: g_rw_lock_writer_lock (&w); break; case 5: while (!g_mutex_trylock (&m)) ; break; case 6: { guintptr v; g_pointer_bit_lock_and_get (&ptr, 0, &v); break; } } }
static void unlock (void) { switch (kind) { case 0: case 5: g_mutex_unlock (&m); break; case 1: g_bit_unlock (&bit, 3); break; case 2: g_pointer_bit_unlock (&ptr, 1); break; case 3: g_rec_mutex_unlock (&r); break; case 4: g_rw_lock_writer_unlock (&w); break; case 6: g_pointer_bit_unlock (&ptr, 0); break; } }
static gpointer work (gpointer n) { gint64 i = 0; guint x = GPOINTER_TO_UINT (n) * 7919 + 1; volatile int k;
  while (!g_atomic_int_get (&stop)) { lock (); if (d.a != d.b || d.b != d.c) bad++; d.a++; d.b++; d.c++; unlock (); i++; x = x * 1103515245 + 12345; for (k = (x >> 16) & 31; k; k--) ; }
  gint64 *res = g_new (gint64, 1); *res = i; return res; }
/* a thing made by one thread and read by the other, handed over under the lock: is it complete? */
static gpointer hand (gpointer n) { int me = GPOINTER_TO_INT (n); gint64 i = 0;
  while (1) { g_mutex_lock (&mm); while (turn != me && !g_atomic_int_get (&stop)) g_cond_wait (&cv, &mm); if (g_atomic_int_get (&stop)) { g_cond_broadcast (&cv); g_mutex_unlock (&mm); break; }
    if (d.a != d.b) bad++; d.a = d.b = i + me; turn = (me + 1) % T; g_cond_broadcast (&cv); g_mutex_unlock (&mm); i++; }
  gint64 *res = g_new (gint64, 1); *res = i; return res; }
static gpointer data (gpointer n) { gint64 i = 0; char k[8]; g_snprintf (k, 8, "k%d", GPOINTER_TO_INT (n)); GQuark mine = g_quark_from_string (k);   /* properties of one object from all sides: the bit lock of every GObject */
  while (!g_atomic_int_get (&stop)) { gint *v = g_new (gint, 2); v[0] = v[1] = (gint) i; g_object_set_qdata_full (obj, mine, v, g_free); gint *u = g_object_get_qdata (obj, mine); if (u != v || u[0] != (gint) i || u[1] != u[0]) bad++;
    g_object_ref (obj); g_object_set_qdata_full (obj, q, g_new0 (gint, 1), g_free); g_object_unref (obj); i++; }
  g_object_set_qdata (obj, mine, NULL); gint64 *res = g_new (gint64, 1); *res = i; return res; }
static gpointer types (gpointer n) { gint64 i = 0; while (!g_atomic_int_get (&stop)) { GObject *o = g_object_new (G_TYPE_OBJECT, NULL); GClosure *c = g_cclosure_new (G_CALLBACK (g_free), NULL, NULL); g_closure_ref (c); g_closure_sink (c); gulong h = g_signal_connect_closure (o, "notify", c, FALSE); g_closure_unref (c); if (!g_signal_handler_is_connected (o, h) || o->ref_count != 1) bad++; g_signal_handler_disconnect (o, h); g_object_unref (o); i++; } gint64 *res = g_new (gint64, 1); *res = i; return res; }
int main (int argc, char **argv) { T = argc > 1 ? atoi (argv[1]) : 3; int S = argc > 2 ? atoi (argv[2]) : 3, wrong = 0; const char *N[] = { "mutex", "bit lock", "pointer bit lock", "recursive mutex", "writer lock", "trylock", "pointer bit lock and get", "condition, one after the other", "properties of an object", "objects, closures, signals" };
  obj = g_object_new (G_TYPE_OBJECT, NULL); q = g_quark_from_static_string ("all");
  for (kind = 0; kind < 10; kind++) { GThread *t[16]; gint64 sum = 0; memset (&d, 0, sizeof d); bad = 0; stop = 0; turn = 0; gint64 s = g_get_monotonic_time ();
    for (int i = 0; i < T; i++) t[i] = g_thread_new ("w", kind < 7 ? work : kind == 7 ? hand : kind == 8 ? data : types, GINT_TO_POINTER (i));
    g_usleep (S * 1000000); g_atomic_int_set (&stop, 1); if (kind == 7) { g_mutex_lock (&mm); g_cond_broadcast (&cv); g_mutex_unlock (&mm); }
    for (int i = 0; i < T; i++) { gint64 *x = g_thread_join (t[i]); sum += *x; g_free (x); }
    int ok = !bad && (kind > 6 || (d.a == sum && d.b == sum && d.c == sum)) && obj->ref_count == 1 && bit == 0 && ptr == NULL; wrong += !ok;
    g_print ("%-32s %11" G_GINT64_FORMAT " times, %5.0f ns each: %s\n", N[kind], sum, (g_get_monotonic_time () - s) * 1000.0 / sum, ok ? "good" : "WRONG"); }
  return wrong; }
