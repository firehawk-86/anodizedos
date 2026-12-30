/* speler.c: two programs beside ours. mpv draws into a place of our window and listens on a private line (a socket pair,
 * so nothing on disk and nobody else can reach it; mpv ends when we are gone). cathode-zoek finds the film. */
#include "speler.h"
#include <gdk/gdkx.h>
#include <gio/gunixinputstream.h>
#include <glib-unix.h>
#include <json-glib/json-glib.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <signal.h>
#include <errno.h>
#include <string.h>
#include <unistd.h>

static GtkWidget *plek; static const SpelerDoen *doen;
static GSubprocess *mpv, *hulp; static int lijn = -1; static GOutputStream *vraag; static guint klok;
static int nr; static char *film, *naam; static double vanaf, totaal; static gboolean bezig, geladen, staat, zichtbaar = TRUE, stil; static int volume = 100;
static Keuzes keuzes; static GString *rij; static guint wachter;   /* what mpv has not taken yet */
static int wil, loopt;   /* mpv's numbers of the film we asked for and of the one it is busy with: what it still says about the one before does not count */

void praat(const char *f, ...)
{
    static int aan = -1; if (aan < 0) aan = g_getenv("CATHODE_PRAAT") != NULL; if (!aan) return;
    va_list a; va_start(a, f); char *s = g_strdup_vprintf(f, a); va_end(a); g_printerr("%" G_GINT64_FORMAT " %s\n", g_get_real_time() / 1000, s); g_free(s);
}
static void ot_weg(gpointer p) { Ondertitel *o = p; g_free(o->taal); g_free(o->naam); g_free(o->url); g_free(o); }
const Keuzes *speler_keuzes(void) { return &keuzes; }
static char *js(const char *s) { JsonNode *n = json_node_init_string(json_node_alloc(), s ? s : ""); char *r = json_to_string(n, FALSE); json_node_unref(n); return r; }
static const char *jstr(JsonObject *o, const char *k) { JsonNode *n = json_object_get_member(o, k); return n && JSON_NODE_HOLDS_VALUE(n) && json_node_get_value_type(n) == G_TYPE_STRING ? json_node_get_string(n) : NULL; }
static double jnum(JsonObject *o, const char *k) { JsonNode *n = json_object_get_member(o, k); if (!n || !JSON_NODE_HOLDS_VALUE(n)) return -1; GType t = json_node_get_value_type(n); return t == G_TYPE_INT64 || t == G_TYPE_DOUBLE ? json_node_get_double(n) : -1; }
static gboolean jja(JsonObject *o, const char *k) { JsonNode *n = json_object_get_member(o, k); return n && JSON_NODE_HOLDS_VALUE(n) && json_node_get_value_type(n) == G_TYPE_BOOLEAN && json_node_get_boolean(n); }
static JsonArray *jrij(JsonObject *o, const char *k) { JsonNode *n = json_object_get_member(o, k); return n && JSON_NODE_HOLDS_ARRAY(n) ? json_node_get_array(n) : NULL; }

/* never wait for a player that is busy: what does not fit goes as soon as there is room */
static gboolean leeg(int fd, GIOCondition c, gpointer d)
{
    while (rij->len) { ssize_t n = send(fd, rij->str, rij->len, MSG_NOSIGNAL | MSG_DONTWAIT); if (n > 0) g_string_erase(rij, 0, n); else if (n < 0 && errno == EINTR) continue; else if (n < 0 && errno == EAGAIN) return G_SOURCE_CONTINUE; else { g_string_truncate(rij, 0); break; } }
    wachter = 0; return G_SOURCE_REMOVE;
}
static void zeg(const char *f, ...) G_GNUC_PRINTF(1, 2);
static void zeg(const char *f, ...)
{
    if (lijn < 0) return;
    if (!rij) rij = g_string_new(NULL);
    va_list a; va_start(a, f); g_string_append_vprintf(rij, f, a); va_end(a); if (!wachter && leeg(lijn, G_IO_OUT, NULL)) wachter = g_unix_fd_add(lijn, G_IO_OUT, leeg, NULL);
}

/* ---- mpv ---- */
static void mpv_weg(void) { if (wachter) { g_source_remove(wachter); wachter = 0; } if (rij) g_string_truncate(rij, 0); wil = loopt = 0; if (lijn >= 0) { close(lijn); lijn = -1; } g_clear_object(&mpv); }
static void mpv_regel(const char *r)
{
    JsonParser *p = json_parser_new(); JsonNode *w; JsonObject *o; const char *e; praat("mpv: %s", r);
    if (!json_parser_load_from_data(p, r, -1, NULL) || !(w = json_parser_get_root(p)) || !JSON_NODE_HOLDS_OBJECT(w)) { g_object_unref(p); return; }
    o = json_node_get_object(w); e = jstr(o, "event");
    if (!e && jnum(o, "request_id") == 100 + nr) {   /* the answer to loadfile */
        JsonNode *q = json_object_get_member(o, "data"); int id = q && JSON_NODE_HOLDS_OBJECT(q) ? (int)jnum(json_node_get_object(q), "playlist_entry_id") : 0;
        if (id > 0) wil = id; else if (bezig) { bezig = FALSE; doen->fout("speler", jstr(o, "error") ? jstr(o, "error") : ""); }
    } else if (!e) { if (jnum(o, "request_id") == 7 && geladen) { double t = jnum(o, "data"); if (t >= 0) doen->tijd(t, totaal); } else if (jnum(o, "request_id") == 9 && geladen && g_strcmp0(jstr(o, "error"), "success")) doen->geenondertitel(); }
    else if (!strcmp(e, "start-file")) loopt = (int)jnum(o, "playlist_entry_id");
    else if (!strcmp(e, "file-loaded")) { if (bezig && wil && loopt == wil) { geladen = TRUE; doen->stap(2); } }
    else if (!strcmp(e, "playback-restart")) { if (geladen) { if (bezig) { bezig = FALSE; doen->stap(3); } zeg("{\"command\":[\"get_property\",\"time-pos\"],\"request_id\":7}\n"); } }
    else if (!strcmp(e, "end-file")) { const char *q = jstr(o, "reason"); if (q && !strcmp(q, "error") && wil && (int)jnum(o, "playlist_entry_id") == wil) { bezig = geladen = FALSE; const char *t = jstr(o, "file_error"); doen->fout("speler", t ? t : ""); } }
    else if (!strcmp(e, "property-change")) {
        int id = (int)jnum(o, "id");
        if (id == 1) { staat = jja(o, "data"); if (geladen) doen->pauze(staat); }
        else if (id == 2) { double d = jnum(o, "data"); if (d > 0) totaal = d; }
        else if (id == 3 && geladen && !bezig) doen->wacht(jja(o, "data"));
        else if (id == 4 && geladen && jja(o, "data")) doen->einde();
    }
    g_object_unref(p);
}
static void mpv_lees(GObject *b, GAsyncResult *a, gpointer d)
{
    char *r = g_data_input_stream_read_line_finish(G_DATA_INPUT_STREAM(b), a, NULL, NULL);
    if (r) { if (d == mpv) mpv_regel(r); g_free(r); g_data_input_stream_read_line_async(G_DATA_INPUT_STREAM(b), G_PRIORITY_DEFAULT, NULL, mpv_lees, d); return; }
    if (d == mpv) { gboolean was = bezig || geladen; bezig = geladen = FALSE; mpv_weg(); if (was) doen->fout("speler", "mpv"); }   /* stopped without us asking */
    g_object_unref(b); g_object_unref(d);
}
/* mpv does not always notice that its line is gone, for instance when Cathode is killed in the middle of a film: then the sound went on without a window. The kernel ends the child with us; there is nothing in it to save. */
static void mee_dicht(gpointer d) { prctl(PR_SET_PDEATHSIG, SIGKILL); if (getppid() != GPOINTER_TO_INT(d)) _exit(1); }
static gboolean mpv_start(void)
{
    int s[2]; GError *e = NULL; char wid[40]; if (mpv) return TRUE;
    if (socketpair(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, s)) return FALSE;
    gtk_widget_realize(plek); g_snprintf(wid, sizeof wid, "--wid=%lu", (unsigned long)gdk_x11_window_get_xid(gtk_widget_get_window(plek))); gdk_display_sync(gtk_widget_get_display(plek));
    const char *a[] = { "mpv", wid, "--input-ipc-client=fd://3", "--idle=yes", "--keep-open=yes", "--force-window=no", "--ytdl=no", "--osc=no", "--osd-level=0", "--no-input-default-bindings", "--input-vo-keyboard=no", "--input-cursor=no", "--input-media-keys=no", "--cursor-autohide=no", "--load-scripts=no", "--load-stats-overlay=no", "--load-console=no",
        "--load-commands=no", "--load-context-menu=no", "--load-positioning=no", "--load-select=no", "--load-auto-profiles=no", "--media-controls=no", "--resume-playback=no", "--save-position-on-quit=no", "--terminal=no", "--audio-client-name=Cathode", "--sub-auto=no", "--alang=", "--slang=", NULL };
    GSubprocessLauncher *l = g_subprocess_launcher_new(G_SUBPROCESS_FLAGS_NONE); g_subprocess_launcher_take_fd(l, s[1], 3); g_subprocess_launcher_set_child_setup(l, mee_dicht, GINT_TO_POINTER(getpid()), NULL); mpv = g_subprocess_launcher_spawnv(l, a, &e); g_object_unref(l);
    if (!mpv) { g_warning("mpv: %s", e->message); g_error_free(e); close(s[0]); return FALSE; }
    lijn = s[0]; GInputStream *in = g_unix_input_stream_new(dup(lijn), TRUE); GDataInputStream *d = g_data_input_stream_new(in); g_object_unref(in);
    g_data_input_stream_read_line_async(d, G_PRIORITY_DEFAULT, NULL, mpv_lees, g_object_ref(mpv));
    zeg("{\"command\":[\"observe_property\",1,\"pause\"]}\n{\"command\":[\"observe_property\",2,\"duration\"]}\n{\"command\":[\"observe_property\",3,\"paused-for-cache\"]}\n{\"command\":[\"observe_property\",4,\"eof-reached\"]}\n"); speler_volume(volume); speler_stil(stil); return TRUE;
}
static gboolean tik(gpointer d) { if (geladen && !staat) { zeg("{\"command\":[\"get_property\",\"time-pos\"],\"request_id\":7}\n"); if (g_getenv("CATHODE_PRAAT")) zeg("{\"command\":[\"get_property\",\"frame-drop-count\"],\"request_id\":5}\n{\"command\":[\"get_property\",\"decoder-frame-drop-count\"],\"request_id\":6}\n"); } return G_SOURCE_CONTINUE; }

/* ---- the helper ---- */
static void hulp_regel(const char *r)
{
    JsonParser *p = json_parser_new(); JsonNode *w; praat("zoek: %.300s", r);
    if (!json_parser_load_from_data(p, r, -1, NULL) || !(w = json_parser_get_root(p)) || !JSON_NODE_HOLDS_OBJECT(w)) { g_object_unref(p); return; }
    JsonObject *o = json_node_get_object(w); JsonArray *a;
    if ((int)jnum(o, "nr") != nr || !film) { g_object_unref(p); return; }   /* the answer to an earlier question */
    if (jstr(o, "fout")) { bezig = FALSE; doen->fout(jstr(o, "fout"), jstr(o, "tekst") ? jstr(o, "tekst") : ""); g_object_unref(p); return; }
    keuzes.hoogte = (int)jnum(o, "hoogte"); keuzes.snel = (int)jnum(o, "snel"); keuzes.live = jja(o, "live"); totaal = MAX(0, jnum(o, "duur")); g_array_set_size(keuzes.hoogtes, 0); g_ptr_array_set_size(keuzes.ondertitels, 0);
    if ((a = jrij(o, "hoogtes"))) for (guint i = 0; i < json_array_get_length(a); i++) { int h = (int)json_array_get_int_element(a, i); g_array_append_val(keuzes.hoogtes, h); }
    if ((a = jrij(o, "ondertitels"))) for (guint i = 0; i < json_array_get_length(a); i++) { JsonNode *n = json_array_get_element(a, i); if (!JSON_NODE_HOLDS_OBJECT(n)) continue; JsonObject *q = json_node_get_object(n); if (!jstr(q, "url")) continue; Ondertitel *t = g_new0(Ondertitel, 1); t->taal = g_strdup(jstr(q, "taal")); t->naam = g_strdup(jstr(q, "naam")); t->url = g_strdup(jstr(q, "url")); t->machine = jja(q, "machine"); g_ptr_array_add(keuzes.ondertitels, t); }
    /* picture and sound are two streams; the length before each address keeps any sign in it from having a meaning */
    GString *g = g_string_new("edl://"); if ((a = jrij(o, "stukken"))) for (guint i = 0; i < json_array_get_length(a); i++) { const char *u = json_array_get_string_element(a, i); if (u && (g_str_has_prefix(u, "https://") || (g_getenv("CATHODE_FILM") && g_str_has_prefix(u, "file://")))) g_string_append_printf(g, "!new_stream;!no_clip;!no_chapters;%%%zu%%%s;", strlen(u), u); }
    if (!mpv_start()) { bezig = FALSE; doen->fout("speler", "mpv"); }
    else {
        char *u = js(g->str), *t = js(naam), sec[G_ASCII_DTOSTR_BUF_SIZE]; g_ascii_formatd(sec, sizeof sec, "%.1f", vanaf);
        zeg("{\"command\":[\"set_property\",\"pause\",false]}\n{\"command\":[\"set_property\",\"vid\",\"%s\"]}\n{\"command\":{\"name\":\"loadfile\",\"url\":%s,\"flags\":\"replace\",\"options\":{\"start\":\"%s\",\"force-media-title\":%s}},\"request_id\":%d}\n", zichtbaar ? "auto" : "no", u, vanaf > 0 && !keuzes.live ? sec : "none", t, 100 + nr);
        g_free(u); g_free(t); doen->stap(1);
    }
    g_string_free(g, TRUE); g_object_unref(p);
}
static void hulp_lees(GObject *b, GAsyncResult *a, gpointer d)
{
    char *r = g_data_input_stream_read_line_finish(G_DATA_INPUT_STREAM(b), a, NULL, NULL);
    if (r) { if (d == hulp) hulp_regel(r); g_free(r); g_data_input_stream_read_line_async(G_DATA_INPUT_STREAM(b), G_PRIORITY_DEFAULT, NULL, hulp_lees, d); return; }
    if (d == hulp) { g_clear_object(&hulp); vraag = NULL; if (bezig && !geladen) { bezig = FALSE; doen->fout("hulp", "yt-dlp"); } }
    g_object_unref(b); g_object_unref(d);
}
void speler_warm(void)
{
    if (hulp) return;
    const char *w = g_getenv("CATHODE_HULP"); GError *e = NULL; if (!w) w = "/usr/lib/anodizedos/cathode-zoek";
    if (!(hulp = g_subprocess_new(G_SUBPROCESS_FLAGS_STDIN_PIPE | G_SUBPROCESS_FLAGS_STDOUT_PIPE, &e, w, NULL))) { g_warning("%s", e->message); g_error_free(e); return; }
    vraag = g_subprocess_get_stdin_pipe(hulp); GDataInputStream *d = g_data_input_stream_new(g_subprocess_get_stdout_pipe(hulp)); g_data_input_stream_read_line_async(d, G_PRIORITY_DEFAULT, NULL, hulp_lees, g_object_ref(hulp));
}

/* ---- for the window ---- */
void speler_begin(GtkWidget *p, const SpelerDoen *d) { plek = p; doen = d; keuzes.hoogtes = g_array_new(FALSE, FALSE, sizeof(int)); keuzes.ondertitels = g_ptr_array_new_with_free_func(ot_weg); }
void speler_stop(void) { nr++; wil = 0; bezig = geladen = FALSE; g_clear_pointer(&film, g_free); if (klok) { g_source_remove(klok); klok = 0; } zeg("{\"command\":[\"stop\"]}\n"); }
void speler_speel(const char *id, int hoogte, double v, const char *t)
{
    char *i = g_strdup(id), *n = g_strdup(t); speler_stop(); film = i; g_free(naam); naam = n; vanaf = v; totaal = 0; bezig = TRUE; staat = FALSE; keuzes.hoogte = keuzes.snel = 0; g_array_set_size(keuzes.hoogtes, 0); speler_warm();
    char *s = g_strdup_printf("{\"nr\":%d,\"id\":\"%s\",\"hoogte\":%d}\n", nr, id, hoogte);
    if (!vraag || !g_output_stream_write_all(vraag, s, strlen(s), NULL, NULL, NULL)) { bezig = FALSE; doen->fout("hulp", "yt-dlp"); }
    g_free(s); klok = g_timeout_add(500, tik, NULL);
}
void speler_dicht(void) { speler_stop(); mpv_weg(); if (hulp) { g_output_stream_close(vraag, NULL, NULL); g_clear_object(&hulp); vraag = NULL; } }
gboolean speler_staat(void) { return staat; }
void speler_pauze(gboolean ja) { zeg("{\"command\":[\"set_property\",\"pause\",%s]}\n", ja ? "true" : "false"); }
void speler_naar(double s) { char b[G_ASCII_DTOSTR_BUF_SIZE]; if (!geladen) return; zeg("{\"command\":[\"seek\",%s,\"absolute\"]}\n", g_ascii_formatd(b, sizeof b, "%.2f", MAX(0, s))); }
void speler_volume(int v) { volume = CLAMP(v, 0, 100); zeg("{\"command\":[\"set_property\",\"volume\",%d]}\n", volume); }
void speler_stil(gboolean ja) { stil = ja; zeg("{\"command\":[\"set_property\",\"mute\",%s]}\n", ja ? "true" : "false"); }
void speler_beeld(gboolean ja) { if (ja == zichtbaar) return; zichtbaar = ja; if (geladen) zeg("{\"command\":[\"set_property\",\"vid\",\"%s\"]}\n", ja ? "auto" : "no"); }
void speler_ondertitel(const Ondertitel *o)
{
    zeg("{\"command\":[\"sub-remove\"]}\n"); if (!o) return;
    char *u = js(o->url), *n = js(o->naam), *t = js(o->taal); zeg("{\"command\":[\"sub-add\",%s,\"select\",%s,%s],\"request_id\":9}\n", u, n, t); g_free(u); g_free(n); g_free(t);
}
