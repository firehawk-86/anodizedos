/* glib-druk.c: puts GLib's own thread code under pressure on two processors; a lost wake-up shows as a hang, wrong ordering as a wrong count.
   A second argument runs only the first test. Build with the cross compiler, run on the G5 with LD_LIBRARY_PATH=folder of our GLib. */
#include <gio/gio.h>
#include <stdio.h>
#include <stdlib.h>
static int seconds = 6, bad;
static double now(void) { return g_get_monotonic_time() / 1e6; }

/* 1. store then load of two variables, through the functions in the library: both threads reading 0 is forbidden.
   Two threads only (one per processor). The control round uses a bare store and load and must show the forbidden result, otherwise the test sees nothing. */
static struct { gint v; char pad[252]; } X, Y, turn[2]; static gint R[2], stop_, bare; static long both, rounds;
static void meet(int me, int i) { __atomic_store_n(&turn[me].v, i, __ATOMIC_RELEASE); while (__atomic_load_n(&turn[!me].v, __ATOMIC_ACQUIRE) < i && !__atomic_load_n(&stop_, __ATOMIC_ACQUIRE)); }
static gpointer sb(gpointer p) { int me = GPOINTER_TO_INT(p), i = 0; volatile int w; gint *mine = me ? &X.v : &Y.v, *other = me ? &Y.v : &X.v; double e = now() + seconds / 2.0;
  while (!__atomic_load_n(&stop_, __ATOMIC_ACQUIRE)) { if (me) { X.v = Y.v = 0; } meet(me, ++i); for (w = me ? i % 17 : (i / 17) % 17; w > 0; w--);
    if (bare) { __atomic_store_n(mine, 1, __ATOMIC_RELAXED); R[me] = __atomic_load_n(other, __ATOMIC_RELAXED); } else { (g_atomic_int_set)(mine, 1); R[me] = (g_atomic_int_get)(other); }
    meet(me, ++i); if (me && !stop_) { rounds++; if (!R[0] && !R[1]) both++; if (!(rounds & 1023) && now() > e) __atomic_store_n(&stop_, 1, __ATOMIC_RELEASE); } meet(me, ++i); }
  return NULL; }
static void t_sb(void) { for (bare = 1; bare >= 0; bare--) { both = rounds = stop_ = turn[0].v = turn[1].v = 0; __sync_synchronize(); GThread *a = g_thread_new("a", sb, GINT_TO_POINTER(0)); sb(GINT_TO_POINTER(1)); g_thread_join(a);
    printf("store-load %s: %ld rounds, both read 0: %ld times\n", bare ? "control (bare)" : "GLib", rounds, both); if (!bare && both) bad++; if (bare && !both) puts("  the control saw nothing: this test says nothing here"); } }

/* 2. two main loops that wake each other */
typedef struct { GMainContext *c; GMainLoop *l; } L; static L la, lb; static long pings; static double end;
static gboolean ping(gpointer p); static void post(GMainContext *c, GSourceFunc f) { GSource *s = g_idle_source_new(); g_source_set_priority(s, 0); g_source_set_callback(s, f, NULL, NULL); g_source_attach(s, c); g_source_unref(s); }
static gboolean pong(gpointer p) { post(la.c, ping); return G_SOURCE_REMOVE; }
static gboolean ping(gpointer p) { pings++; if (now() > end) { g_main_loop_quit(lb.l); g_main_loop_quit(la.l); } else post(lb.c, pong); return G_SOURCE_REMOVE; }
static gpointer loop(gpointer p) { L *x = p; g_main_context_push_thread_default(x->c); g_main_loop_run(x->l); return NULL; }
static void t_loop(void) { la.c = g_main_context_new(); lb.c = g_main_context_new(); la.l = g_main_loop_new(la.c, 0); lb.l = g_main_loop_new(lb.c, 0); end = now() + seconds;
  GThread *a = g_thread_new("la", loop, &la), *b = g_thread_new("lb", loop, &lb); post(la.c, ping); g_thread_join(a); g_thread_join(b); printf("main loops: %ld wake-ups to and fro\n", pings); }

/* 3. thread pool + queue: contents must arrive whole */
typedef struct { long a, b, c; } M; static GAsyncQueue *q; static gint made;
static void work(gpointer d, gpointer u) { M *m = d; m->b = m->a * 3; m->c = m->a ^ m->b; g_async_queue_push(q, m); }
static void t_pool(void) { q = g_async_queue_new(); GThreadPool *p = g_thread_pool_new(work, NULL, 4, FALSE, NULL); long n = 0, wrong = 0, out = 0; double e = now() + seconds;
  while (now() < e || out) { while (now() < e && out < 64) { M *m = g_slice_new0(M); m->a = ++n; g_thread_pool_push(p, m, NULL); out++; }
    M *m = g_async_queue_timeout_pop(q, 5000000); if (!m) { printf("pool: LOST %ld\n", out); bad++; break; } if (m->b != m->a * 3 || m->c != (m->a ^ m->b)) wrong++; g_slice_free(M, m); out--; }
  g_thread_pool_free(p, FALSE, TRUE); printf("thread pool: %ld jobs, %ld wrong\n", n, wrong); if (wrong) bad++; }

/* 4. cancelling while another thread connects or waits */
static gint hits; static void hit(GCancellable *c, gpointer d) { g_atomic_int_inc(&hits); }
static gpointer canc(gpointer c) { g_cancellable_cancel(c); g_object_unref(c); return NULL; }
static void t_canc(void) { long n = 0, miss = 0; double e = now() + seconds; while (now() < e) { GCancellable *c = g_cancellable_new(); GPollFD f; hits = 0; gboolean fd = n & 1 && g_cancellable_make_pollfd(c, &f);
    GThread *t = g_thread_new("c", canc, g_object_ref(c)); gulong id = g_cancellable_connect(c, G_CALLBACK(hit), NULL, NULL);
    if (fd) { if (g_poll(&f, 1, 4000) != 1) { miss++; } g_cancellable_release_fd(c); } g_thread_join(t); if (id) g_cancellable_disconnect(c, id); if (g_atomic_int_get(&hits) != 1) miss++; g_object_unref(c); n++; }
  printf("cancel: %ld times, %ld missed\n", n, miss); if (miss) bad++; }

/* 5. GTask in a thread, answer through the main loop; signals and references from two threads */
static long tasks; static GMainLoop *ml; static void tw(GTask *t, gpointer s, gpointer d, GCancellable *c) { g_task_return_int(t, GPOINTER_TO_INT(d) + 1); }
static void td(GObject *o, GAsyncResult *r, gpointer d) { if (g_task_propagate_int(G_TASK(r), NULL) != tasks + 1) bad++; tasks++; if (now() > end) { g_main_loop_quit(ml); return; } GTask *t = g_task_new(NULL, NULL, td, NULL); g_task_set_task_data(t, GINT_TO_POINTER(tasks), NULL); g_task_run_in_thread(t, tw); g_object_unref(t); }
static void t_task(void) { end = now() + seconds; ml = g_main_loop_new(NULL, 0); GTask *t = g_task_new(NULL, NULL, td, NULL); g_task_set_task_data(t, GINT_TO_POINTER(0), NULL); g_task_run_in_thread(t, tw); g_object_unref(t); g_main_loop_run(ml); printf("tasks: %ld\n", tasks); }
static gpointer refs(gpointer o) { for (int i = 0; i < 3000000; i++) { g_object_ref(o); g_object_unref(o); } return NULL; }
static void t_ref(void) { GObject *o = g_object_new(G_TYPE_OBJECT, NULL); double s = now(); GThread *a = g_thread_new("r", refs, o); refs(o); g_thread_join(a); printf("references: %u left (1 is right), %.0f ns each pair\n", o->ref_count, (now() - s) / 3e6 * 1e9); if (o->ref_count != 1) bad++; }
int main(int c, char **v) { if (c > 1) seconds = atoi(v[1]); setvbuf(stdout, NULL, _IOLBF, 0); printf("GLib %u.%u.%u\n", glib_major_version, glib_minor_version, glib_micro_version);
  t_sb(); if (c > 2) return puts(bad ? "NOT GOOD" : "ALL GOOD"), bad; t_loop(); t_pool(); t_canc(); t_task(); t_ref(); puts(bad ? "NOT GOOD" : "ALL GOOD"); return bad != 0; }
