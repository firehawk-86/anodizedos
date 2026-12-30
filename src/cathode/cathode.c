/* cathode.c: Cathode, looking up and watching YouTube films without its website. The website keeps both processors of a
 * G5 busy before a film starts; its data service answers a search in less than a second. This file: the window, the way
 * from page to page and what is remembered. ontleed.c reads the answers, raster.c draws the films, speler.c plays. */
#include <glib/gstdio.h>
#include <gtk/gtk.h>
#include <gdk/gdkx.h>
#include <libsoup/soup.h>
#include <json-glib/json-glib.h>
#include <string.h>
#include <math.h>
#include "ontleed.h"
#include "raster.h"
#include "speler.h"
#define MAXITEMS 300
#define AGENT "Cathode/1.0 (AnodizedOS)"

typedef enum { P_NIEUW, P_GEKEKEN, P_ZOEK, P_KANAAL, P_LIJST, P_FILM } PlekSoort;
typedef struct { int ref; PlekSoort soort; char *sleutel, *naam, *token, *fout; GPtrArray *items; double boven; gboolean bezig, klaar; Item *film; Lading *info; int open; gboolean rbezig, rklaar; char *rfout; } Plek;   /* open: pictures of the channels still on their way; r...: the comments, kept in info */

static GtkApplication *app; static GtkWidget *venster, *stapel, *balk, *kop, *kopnaam, *kopvolg, *kopknop, *terugknop, *zoekveld, *knopnieuw, *knopgekeken, *leegtekst, *leegknop, *strook, *strooknaam, *strookknop, *leegplaat;
static GtkWidget *beeld, *overlay, *melding, *meldtekst, *meldknop, *buis, *bed, *bedplek, *bedboven, *speelknop, *tijdtekst, *schuif, *geluidknop, *volumeschuif, *hoogteknop, *ccknop, *volknop, *filmnaam, *filmregel, *filmkanaal, *filmvolg, *rechts, *beschrijving, *links, *filmvak, *kolom, *tekstrol, *tabhierna, *tabreacties, *zijstapel, *rrol, *rlijst, *raantal, *rmeer;
static Raster *raster, *naast; static GPtrArray *weg, *volgt, *gekeken; static Plek *speelt; static SoupSession *net; static GKeyFile *inst; static char *datamap, *instpad, *hl, *gl;
static gboolean vol, sleept, zelf, klaar_met_film, mislukt; static int stap; static double pos, totaal; static guint verberg, bewaartik, remcookie; static const Ondertitel *ondertitel;

static gboolean pasaan(gpointer d); static gboolean oplink(GtkLabel *l, const char *u, gpointer d); static GtkWidget *tekst(const char *klas), *doos(gboolean staand, int ruim, int rand); static void in(GtkWidget *b, GtkWidget *w, gboolean groei); static void reacties_zet(void); static void toon(void); static void stop(void); static void ga(Plek *p); static void speel(Plek *p, double vanaf);

/* ---- places ---- */
static Plek *plek_nieuw(PlekSoort s, const char *sleutel, const char *naam) { Plek *p = g_new0(Plek, 1); p->ref = 1; p->soort = s; p->sleutel = g_strdup(sleutel); p->naam = g_strdup(naam); p->items = g_ptr_array_new_with_free_func((GDestroyNotify)item_weg); return p; }
static Plek *plek_ref(Plek *p) { p->ref++; return p; }
static void plek_weg(Plek *p) { if (!p || --p->ref) return; g_free(p->sleutel); g_free(p->naam); g_free(p->token); g_free(p->fout); g_free(p->rfout); g_ptr_array_unref(p->items); item_weg(p->film); lading_weg(p->info); g_free(p); }
static Plek *nu(void) { return weg->len ? weg->pdata[weg->len - 1] : NULL; }

/* ---- what is remembered: two lists of lines and a file with settings ---- */
static char *schoon(const char *s) { return g_strdelimit(g_strdup(s ? s : ""), "\t\n\r", ' '); }
static void schrijf(const char *naam, GPtrArray *a, gboolean film)
{
    GString *g = g_string_new(NULL); char pb[G_ASCII_DTOSTR_BUF_SIZE], tb[G_ASCII_DTOSTR_BUF_SIZE];
    for (guint n = 0; n < a->len; n++) {
        Item *i = a->pdata[n]; char *t = schoon(i->titel), *k = schoon(i->kanaal), *d = schoon(i->duur);
        if (film) g_string_append_printf(g, "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%" G_GINT64_FORMAT "\n", i->id, t, k, i->kanaalid ? i->kanaalid : "", d, g_ascii_formatd(pb, sizeof pb, "%.0f", i->pos), g_ascii_formatd(tb, sizeof tb, "%.0f", i->totaal), i->datum); else g_string_append_printf(g, "%s\t%s\n", i->id, t);
        g_free(t); g_free(k); g_free(d);
    }
    char *p = g_build_filename(datamap, naam, NULL); GError *e = NULL; if (!g_file_set_contents_full(p, g->str, g->len, G_FILE_SET_CONTENTS_CONSISTENT, 0600, &e)) { g_warning("%s", e->message); g_error_free(e); }
    g_free(p); g_string_free(g, TRUE);
}
static GPtrArray *lees(const char *naam, gboolean film)
{
    GPtrArray *a = g_ptr_array_new_with_free_func((GDestroyNotify)item_weg); char *p = g_build_filename(datamap, naam, NULL), *s = NULL;
    if (g_file_get_contents(p, &s, NULL, NULL)) {
        char **r = g_strsplit(s, "\n", -1);
        for (int n = 0; r[n]; n++) {
            char **d = g_strsplit(r[n], "\t", -1); int len = g_strv_length(d); Item *i = NULL;
            if (film && len >= 8 && is_video(d[0])) { i = item_nieuw(VIDEO, d[0]); i->kanaal = g_strdup(d[2]); i->kanaalid = is_kanaal(d[3]) ? g_strdup(d[3]) : NULL; i->duur = g_strdup(d[4]); i->pos = g_ascii_strtod(d[5], NULL); i->totaal = g_ascii_strtod(d[6], NULL); i->datum = g_ascii_strtoll(d[7], NULL, 10); i->regel = geleden(i->datum); }
            else if (!film && len >= 2 && is_kanaal(d[0])) { i = item_nieuw(KANAAL, d[0]); i->kanaalid = g_strdup(d[0]); }
            if (i) { i->titel = g_strdup(d[1]); g_ptr_array_add(a, i); }
            g_strfreev(d);
        }
        g_strfreev(r); g_free(s);
    }
    g_free(p); return a;
}
static void inst_bewaar(void) { GError *e = NULL; if (!g_key_file_save_to_file(inst, instpad, &e)) { g_warning("%s", e->message); g_error_free(e); } }
static int inst_int(const char *k, int anders) { GError *e = NULL; int v = g_key_file_get_integer(inst, "Cathode", k, &e); if (e) { g_error_free(e); return anders; } return v; }
static int zoekin(GPtrArray *a, const char *id) { for (guint n = 0; id && n < a->len; n++) if (!strcmp(((Item *)a->pdata[n])->id, id)) return n; return -1; }
/* how far the owner was in films seen before */
static void merk(GPtrArray *a) { for (guint n = 0; n < a->len; n++) { Item *i = a->pdata[n]; int k = i->soort == VIDEO ? zoekin(gekeken, i->id) : -1; if (k >= 0) { Item *g = gekeken->pdata[k]; if (i != g && (i->pos != g->pos || i->totaal != g->totaal)) { i->pos = g->pos; i->totaal = g->totaal; g_clear_pointer(&i->kaart, cairo_surface_destroy); } } } }
static void onthoud(void)   /* the film that plays */
{
    if (!speelt || stap < 3) return;
    Item *f = speelt->film; int k = zoekin(gekeken, f->id); if (k >= 0) g_ptr_array_remove_index(gekeken, k);
    Item *i = item_nieuw(VIDEO, f->id); i->titel = g_strdup(f->titel); i->kanaal = g_strdup(f->kanaal); i->kanaalid = g_strdup(f->kanaalid); i->duur = g_strdup(f->duur); i->totaal = totaal; i->pos = klaar_met_film ? totaal : pos; i->datum = g_get_real_time() / G_USEC_PER_SEC; i->regel = geleden(i->datum);
    if (!i->duur && totaal > 0) { int s = (int)totaal; i->duur = s >= 3600 ? g_strdup_printf("%d:%02d:%02d", s / 3600, s / 60 % 60, s % 60) : g_strdup_printf("%d:%02d", s / 60, s % 60); }
    g_ptr_array_insert(gekeken, 0, i); if (gekeken->len > MAXITEMS) g_ptr_array_set_size(gekeken, MAXITEMS); schrijf("gekeken.tsv", gekeken, TRUE); if (nu() && nu()->soort == P_GEKEKEN) raster_ververs(raster, FALSE);
}

/* ---- the network ---- */
typedef void (*Klaar)(Lading *l, const char *fout, gpointer d);
typedef struct { Klaar klaar; gpointer d; gboolean rss; GBytes *b; } Vraag;
static void lees_thread(GTask *t, gpointer bron, gpointer d, GCancellable *c) { Vraag *v = d; gsize n; const char *p = g_bytes_get_data(v->b, &n); GError *e = NULL; Lading *l = (v->rss ? ontleed_rss : ontleed)(p ? p : "", n, &e); if (l) g_task_return_pointer(t, l, (GDestroyNotify)lading_weg); else g_task_return_error(t, e ? e : g_error_new(G_IO_ERROR, G_IO_ERROR_FAILED, "empty")); }
static void vraag_weg(gpointer d) { Vraag *v = d; if (v->b) g_bytes_unref(v->b); g_free(v); }
static void gelezen(GObject *b, GAsyncResult *a, gpointer x) { GError *e = NULL; Vraag *v = g_task_get_task_data(G_TASK(a)); Lading *l = g_task_propagate_pointer(G_TASK(a), &e); v->klaar(l, l ? NULL : "lezen", v->d); if (e) { g_warning("%s", e->message); g_error_free(e); } lading_weg(l); }
static void binnen(GObject *b, GAsyncResult *a, gpointer d)
{
    Vraag *v = d; GError *e = NULL; v->b = soup_session_send_and_read_finish(SOUP_SESSION(b), a, &e); SoupMessage *m = soup_session_get_async_result_message(SOUP_SESSION(b), a); guint s = m ? soup_message_get_status(m) : 0;
    if (!v->b || s != 200) { if (e) { g_warning("%s", e->message); g_error_free(e); } else g_warning("status %u", s); v->klaar(NULL, s ? "dienst" : "net", v->d); vraag_weg(v); return; }
    GTask *t = g_task_new(NULL, NULL, gelezen, NULL); g_task_set_task_data(t, v, vraag_weg); g_task_run_in_thread(t, lees_thread); g_object_unref(t);
}
static void stuur(SoupMessage *m, gboolean rss, Klaar k, gpointer d) { Vraag *v = g_new0(Vraag, 1); v->klaar = k; v->d = d; v->rss = rss; soup_session_send_and_read_async(net, m, G_PRIORITY_DEFAULT, NULL, binnen, v); g_object_unref(m); }
static char *js(const char *s) { JsonNode *n = json_node_init_string(json_node_alloc(), s ? s : ""); char *r = json_to_string(n, FALSE); json_node_unref(n); return r; }
/* a question to YouTube's data service: search, next (beside a film) or browse (channel, playlist) */
static void dienst(const char *eind, const char *veld, const char *waarde, const char *extra, Klaar k, gpointer d)
{
    char *w = js(waarde), *b = g_strdup_printf("{\"context\":{\"client\":{\"clientName\":\"WEB\",\"clientVersion\":\"2.20261201.00.00\",\"hl\":\"%s\",\"gl\":\"%s\"}},\"%s\":%s%s}", hl, gl, veld, w, extra ? extra : ""), *u; const char *proef = g_getenv("CATHODE_DIENST"); u = g_strdup_printf("%s/youtubei/v1/%s?prettyPrint=false", proef ? proef : "https://www.youtube.com", eind);   /* CATHODE_DIENST: proef-dienst.py, for testing without asking YouTube */
   
    SoupMessage *m = soup_message_new("POST", u); GBytes *g = g_bytes_new_take(b, strlen(b)); soup_message_set_request_body_from_bytes(m, "application/json", g); g_bytes_unref(g); stuur(m, FALSE, k, d); g_free(w); g_free(u);
}

/* ---- pictures ---- */
/* Our own store, one file per address: the one of libsoup (SoupCache) does not give its files back on this big-endian Mac ("Connection terminated unexpectedly"). */
#define BEELDDAGEN 14
#define BEELDRUIMTE (40 << 20)
static char *beeldmap;
typedef struct { Raster *r; Item *i; char *u, *pad; gboolean net; } Haal;   /* net: the bytes came from the network, so keep them */
typedef struct { char *pad; gint64 tijd, maat; } Bestand;
static void haal_weg(Haal *h) { item_weg(h->i); g_free(h->u); g_free(h->pad); g_free(h); }
static void bestand_weg(gpointer d) { g_free(((Bestand *)d)->pad); g_free(d); }
static int nieuwst_eerst(gconstpointer a, gconstpointer b) { gint64 x = (*(Bestand **)a)->tijd, y = (*(Bestand **)b)->tijd; return x < y ? 1 : x > y ? -1 : 0; }
static gpointer opruimen(gpointer d)   /* once, at the start, in its own thread: pictures older than two weeks go, and the oldest ones when there are too many */
{
    GDir *m = g_dir_open(beeldmap, 0, NULL); const char *n; if (!m) return NULL;
    GPtrArray *l = g_ptr_array_new_with_free_func(bestand_weg); gint64 nu = g_get_real_time() / G_USEC_PER_SEC, som = 0;
    while ((n = g_dir_read_name(m))) { char *f = g_build_filename(beeldmap, n, NULL); GStatBuf s; if (g_lstat(f, &s) || !S_ISREG(s.st_mode)) { g_free(f); continue; } Bestand *b = g_new(Bestand, 1); b->pad = f; b->tijd = s.st_mtime; b->maat = s.st_size; g_ptr_array_add(l, b); }
    g_dir_close(m); g_ptr_array_sort(l, nieuwst_eerst);
    for (guint i = 0; i < l->len; i++) { Bestand *b = l->pdata[i]; som += b->maat; if (som > BEELDRUIMTE || nu - b->tijd > BEELDDAGEN * 86400) g_unlink(b->pad); }
    g_ptr_array_unref(l); return NULL;
}
static void plaat_thread(GTask *t, gpointer bron, gpointer d, GCancellable *c)   /* d: the bytes from the network, or NULL: look in the store */
{
    Haal *h = g_object_get_data(G_OBJECT(t), "haal"); GBytes *g = d ? g_bytes_ref(d) : NULL; GError *e = NULL;
    if (!g) { char *w = NULL; gsize n = 0; if (!g_file_get_contents(h->pad, &w, &n, &e)) { g_task_return_error(t, e); return; } g = g_bytes_new_take(w, n); }
    GInputStream *s = g_memory_input_stream_new_from_bytes(g); GdkPixbuf *p = gdk_pixbuf_new_from_stream(s, NULL, &e); g_object_unref(s);
    if (p && d) g_file_set_contents_full(h->pad, g_bytes_get_data(g, NULL), g_bytes_get_size(g), G_FILE_SET_CONTENTS_CONSISTENT, 0600, NULL);
    g_bytes_unref(g); if (p) g_task_return_pointer(t, p, g_object_unref); else g_task_return_error(t, e);
}
static void plaat_binnen(GObject *b, GAsyncResult *a, gpointer d);
static void plaat_klaar(GObject *b, GAsyncResult *a, gpointer d)
{
    Haal *h = d; GdkPixbuf *p = g_task_propagate_pointer(G_TASK(a), NULL);
    if (!p && !h->net) { SoupMessage *m = soup_message_new("GET", h->u); if (m) { h->net = TRUE; soup_session_send_and_read_async(net, m, G_PRIORITY_LOW, NULL, plaat_binnen, h); g_object_unref(m); return; } }
    praat(p ? "picture from %s" : "no picture from %s", h->net ? "the network" : "the store"); raster_beeld(h->r, h->i, p); g_clear_object(&p); haal_weg(h);
}
static void plaat_open(Haal *h, GBytes *g) { GTask *t = g_task_new(NULL, NULL, plaat_klaar, h); g_object_set_data(G_OBJECT(t), "haal", h); if (g) g_task_set_task_data(t, g, (GDestroyNotify)g_bytes_unref); g_task_run_in_thread(t, plaat_thread); g_object_unref(t); }
static void plaat_binnen(GObject *b, GAsyncResult *a, gpointer d)
{
    Haal *h = d; GError *e = NULL; GBytes *g = soup_session_send_and_read_finish(SOUP_SESSION(b), a, &e); SoupMessage *m = soup_session_get_async_result_message(SOUP_SESSION(b), a);
    if (g && m && soup_message_get_status(m) == 200 && g_bytes_get_size(g)) { plaat_open(h, g); return; }
    praat("no picture: status %u, %s", m ? soup_message_get_status(m) : 0, e ? e->message : "-"); g_clear_error(&e); if (g) g_bytes_unref(g); raster_beeld(h->r, h->i, NULL); haal_weg(h);
}
static void haal(Raster *r, Item *i)
{
    Haal *h = g_new0(Haal, 1); h->r = r; h->i = item_ref(i); h->u = i->plaat ? g_strdup(i->plaat) : g_strdup_printf("https://i.ytimg.com/vi/%s/mqdefault.jpg", i->id);
    char *n = g_compute_checksum_for_string(G_CHECKSUM_SHA1, h->u, -1); h->pad = g_build_filename(beeldmap, n, NULL); g_free(n); plaat_open(h, NULL);
}

/* ---- filling a page ---- */
static const char *netfout(const char *f) { return !strcmp(f, "net") ? T("Geen verbinding met YouTube. Kijk of deze Mac internet heeft.", "No connection to YouTube. Check whether this Mac is online.") : !strcmp(f, "dienst") ? T("YouTube geeft nu geen antwoord. Probeer het over een minuut nog eens.", "YouTube does not answer right now. Try again in a minute.") : T("YouTube antwoordt anders dan Cathode verwacht. Kijk bij Programma's en updates of er een nieuwere versie is.", "YouTube's answer is not what Cathode expects. Look in Programs and Updates for a newer version."); }
static void bij(Lading *l, const char *fout, gpointer d)
{
    Plek *p = d; p->bezig = FALSE; p->klaar = TRUE; g_clear_pointer(&p->token, g_free);
    if (!l) { if (!p->items->len) { g_free(p->fout); p->fout = g_strdup(fout); } }
    else {
        g_clear_pointer(&p->fout, g_free); if (l->naam && p->soort != P_ZOEK) { g_free(p->naam); p->naam = g_strdup(l->naam); }
        for (guint n = 0; n < l->items->len && p->items->len < MAXITEMS; n++) { Item *i = l->items->pdata[n]; if (zoekin(p->items, i->id) >= 0) continue; if (p->soort == P_KANAAL && !i->kanaal) { i->kanaal = g_strdup(p->naam); i->kanaalid = g_strdup(p->sleutel); } g_ptr_array_add(p->items, item_ref(i)); }
        if (p->items->len < MAXITEMS) p->token = g_strdup(l->token);
        merk(p->items);
    }
    if (p == nu()) toon();
    praat("page: %u films", p->items->len); plek_weg(p);
}
static int nieuwst(gconstpointer a, gconstpointer b) { gint64 x = (*(Item *const *)a)->datum, y = (*(Item *const *)b)->datum; return x < y ? 1 : x > y ? -1 : 0; }
static void bij_rss(Lading *l, const char *fout, gpointer d)
{
    Plek *p = d; if (l) for (guint n = 0; n < l->items->len && n < 10; n++) g_ptr_array_add(p->items, item_ref(l->items->pdata[n])); else if (!p->fout) p->fout = g_strdup(fout);
    if (!--p->open) { p->bezig = FALSE; p->klaar = TRUE; g_ptr_array_sort(p->items, nieuwst); if (p->items->len > MAXITEMS) g_ptr_array_set_size(p->items, MAXITEMS); if (p->items->len) g_clear_pointer(&p->fout, g_free); merk(p->items); if (p == nu()) toon(); }
    plek_weg(p);
}
static void vul(Plek *p)
{
    if (p->bezig || p->klaar) return;
    if (p->soort == P_GEKEKEN) { p->klaar = TRUE; g_ptr_array_unref(p->items); p->items = g_ptr_array_ref(gekeken); return; }
    g_clear_pointer(&p->fout, g_free);
    if (p->soort == P_NIEUW) {
        if (!volgt->len) { p->klaar = TRUE; return; }
        p->bezig = TRUE; p->open = volgt->len;
        for (guint n = 0; n < volgt->len; n++) { char *u = g_strdup_printf("https://www.youtube.com/feeds/videos.xml?channel_id=%s", ((Item *)volgt->pdata[n])->id); stuur(soup_message_new("GET", u), TRUE, bij_rss, plek_ref(p)); g_free(u); }
        return;
    }
    p->bezig = TRUE;
    if (p->soort == P_ZOEK) dienst("search", "query", p->sleutel, NULL, bij, plek_ref(p));
    else if (p->soort == P_KANAAL) dienst("browse", "browseId", p->sleutel, ",\"params\":\"EgZ2aWRlb3PyBgQKAjoA\"", bij, plek_ref(p));   /* its tab with films, newest first */
    else if (p->soort == P_LIJST) { char *s = g_strconcat("VL", p->sleutel, NULL); dienst("browse", "browseId", s, NULL, bij, plek_ref(p)); g_free(s); }
}
static void meer(void)
{
    Plek *p = nu(); if (!p || p->bezig || !p->token || p->soort == P_FILM) return;
    p->bezig = TRUE; char *t = g_strdup(p->token); dienst(p->soort == P_ZOEK ? "search" : "browse", "continuation", t, NULL, bij, plek_ref(p)); g_free(t);
}

/* ---- following ---- */
static gboolean volg_ik(const char *id) { return zoekin(volgt, id) >= 0; }
static void volgknop(GtkWidget *k, const char *id) { gboolean v = volg_ik(id); gtk_button_set_label(GTK_BUTTON(k), v ? T("Niet meer volgen", "Unfollow") : T("Volgen", "Follow")); GtkStyleContext *s = gtk_widget_get_style_context(k); if (v) gtk_style_context_remove_class(s, "suggested-action"); else gtk_style_context_add_class(s, "suggested-action"); gtk_widget_set_visible(k, is_kanaal(id)); }
static void wissel_volg(const char *id, const char *naam)
{
    if (!is_kanaal(id)) return;
    int n = zoekin(volgt, id); if (n >= 0) g_ptr_array_remove_index(volgt, n); else { Item *i = item_nieuw(KANAAL, id); i->titel = g_strdup(naam); i->kanaalid = g_strdup(id); g_ptr_array_add(volgt, i); }
    schrijf("volgt.tsv", volgt, FALSE); for (guint k = 0; k < weg->len; k++) { Plek *p = weg->pdata[k]; if (p->soort == P_NIEUW && !p->bezig) { p->klaar = FALSE; g_ptr_array_set_size(p->items, 0); } }   /* fetched again when it comes into sight */
    toon();
}

/* ---- the film page ---- */
static Plek *lijst_van(const char *id);
static char *klokt(double t) { int s = (int)t; return s >= 3600 ? g_strdup_printf("%d:%02d:%02d", s / 3600, s / 60 % 60, s % 60) : g_strdup_printf("%d:%02d", s / 60, s % 60); }
static void tijd_toon(double t) { char *a = klokt(t), *b = klokt(totaal), *s = speler_keuzes()->live ? g_strdup(T("Live", "Live")) : g_strdup_printf("%s / %s", a, b); if (strcmp(s, gtk_label_get_text(GTK_LABEL(tijdtekst)))) gtk_label_set_text(GTK_LABEL(tijdtekst), s); g_free(a); g_free(b); g_free(s); }
static void knopplaat(GtkWidget *k, const char *naam, const char *tip) { gtk_image_set_from_icon_name(GTK_IMAGE(gtk_button_get_image(GTK_BUTTON(k))), naam, GTK_ICON_SIZE_MENU); gtk_widget_set_tooltip_text(k, tip); atk_object_set_name(gtk_widget_get_accessible(k), tip); }
static void speelstaat(void)
{
    gboolean s = speler_staat() || klaar_met_film || mislukt; const char *i = klaar_met_film ? "media-playlist-repeat-symbolic" : s ? "media-playback-start-symbolic" : "media-playback-pause-symbolic", *t = klaar_met_film ? T("Opnieuw afspelen", "Play again") : s ? T("Afspelen", "Play") : T("Pauze", "Pause"); knopplaat(speelknop, i, t); knopplaat(strookknop, i, t);
}
/* the screensaver waits while there is a film to look at */
static void wakker(void)
{
    static const char *const WIE[][2] = { { "org.xfce.ScreenSaver", "/org/xfce/ScreenSaver" }, { "org.freedesktop.ScreenSaver", "/org/freedesktop/ScreenSaver" } }; static GDBusConnection *c; static int wie;
    gboolean ja = speelt && stap == 3 && !speler_staat() && !klaar_met_film && nu() == speelt; if (ja == (remcookie != 0) || (!c && !(c = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, NULL)))) return;
    if (!ja) { g_dbus_connection_call(c, WIE[wie][0], WIE[wie][1], WIE[wie][0], "UnInhibit", g_variant_new("(u)", remcookie), NULL, G_DBUS_CALL_FLAGS_NO_AUTO_START, -1, NULL, NULL, NULL); remcookie = 0; return; }
    for (wie = 0; wie < 2 && !remcookie; wie++) { GVariant *v = g_dbus_connection_call_sync(c, WIE[wie][0], WIE[wie][1], WIE[wie][0], "Inhibit", g_variant_new("(ss)", "Cathode", T("Er speelt een video", "A video is playing")), G_VARIANT_TYPE("(u)"), G_DBUS_CALL_FLAGS_NO_AUTO_START, 300, NULL, NULL); if (v) { g_variant_get(v, "(u)", &remcookie); g_variant_unref(v); if (remcookie) break; } }
    if (wie > 1) wie = 0;
}
static gboolean buis_teken(GtkWidget *w, cairo_t *c, gpointer d)   /* the line of light of a tube that warms up; how wide it is, is how far the film is */
{
    int b = gtk_widget_get_allocated_width(w), h = gtk_widget_get_allocated_height(w); static const double DEEL[] = { .06, .34, .72, 1 }; double l = MIN(b * .8, 620) * DEEL[CLAMP(stap, 0, 3)], y = h / 2.;
    cairo_pattern_t *p = cairo_pattern_create_radial(0, 0, 0, 0, 0, 1); cairo_pattern_add_color_stop_rgba(p, 0, .72, .84, 1, .5); cairo_pattern_add_color_stop_rgba(p, 1, .72, .84, 1, 0);
    cairo_save(c); cairo_translate(c, b / 2., y); cairo_scale(c, l / 2 + 26, 15); cairo_set_source(c, p); cairo_paint(c); cairo_restore(c); cairo_pattern_destroy(p);
    p = cairo_pattern_create_linear(b / 2. - l / 2, 0, b / 2. + l / 2, 0); cairo_pattern_add_color_stop_rgba(p, 0, 1, 1, 1, 0); cairo_pattern_add_color_stop_rgba(p, .12, 1, 1, 1, 1); cairo_pattern_add_color_stop_rgba(p, .88, 1, 1, 1, 1); cairo_pattern_add_color_stop_rgba(p, 1, 1, 1, 1, 0);
    cairo_set_source(c, p); cairo_rectangle(c, b / 2. - l / 2, y - 1, l, 2); cairo_fill(c); cairo_pattern_destroy(p); return FALSE;
}
static void meld(const char *t, gboolean knop) { gtk_label_set_text(GTK_LABEL(meldtekst), t ? t : ""); gtk_widget_set_visible(meldtekst, t != NULL); gtk_widget_set_visible(meldknop, knop); gtk_widget_set_visible(buis, t == NULL); gtk_widget_show(melding); GdkWindow *g = gtk_widget_get_parent_window(melding) ? gtk_widget_get_window(melding) : NULL; if (g) { gdk_window_ensure_native(g); gdk_window_raise(g); } }
static void op_stap(int s) { stap = s; praat("stap %d", s); if (s < 3) gtk_widget_queue_draw(buis); else { gtk_widget_hide(melding); char *h = g_strdup_printf("%dp", speler_keuzes()->hoogte); gtk_button_set_label(GTK_BUTTON(hoogteknop), h); g_free(h); gtk_widget_set_sensitive(schuif, !speler_keuzes()->live); onthoud(); } speelstaat(); wakker(); }
static void op_fout(const char *soort, const char *tekst)
{
    static const struct { const char *s, *nl, *en; } F[] = {
        { "login", "YouTube wil nu eerst een controle in de browser. Bekijk de video daar, of probeer het later nog eens.", "YouTube wants a check in the browser first. Watch the video there, or try again later." }, { "leeftijd", "Voor deze video moet je bij YouTube zijn ingelogd, vanwege de leeftijdsgrens.", "This video has an age limit; YouTube wants you to sign in." },
        { "leden", "Deze video is alleen voor leden of kopers.", "This video is only for members or buyers." }, { "prive", "Deze video is privé.", "This video is private." }, { "straks", "Deze video is nog niet begonnen.", "This video has not started yet." },
        { "land", "Deze video mag in jouw land niet worden afgespeeld.", "This video is not available in your country." }, { "weg", "Deze video bestaat niet meer.", "This video is no longer there." }, { "net", "Geen verbinding met YouTube. Kijk of deze Mac internet heeft.", "No connection to YouTube. Check whether this Mac is online." },
        { "speler", "mpv kan deze video niet afspelen.", "mpv cannot play this video." }, { "hulp", "Het programma yt-dlp ontbreekt of start niet. Installeer het bij Programma's en updates.", "The program yt-dlp is missing or does not start. Install it in Programs and Updates." },
        { "anders", "YouTube geeft deze video niet vrij. Gebeurt dat bij elke video, kijk dan bij Programma's en updates.", "YouTube does not hand out this video. If that happens with every video, look in Programs and Updates." } };
    guint n = 0; while (n < G_N_ELEMENTS(F) - 1 && strcmp(F[n].s, soort)) n++;
    g_warning("%s: %s", soort, tekst); onthoud(); stap = 0; mislukt = TRUE; meld(T(F[n].nl, F[n].en), TRUE); speelstaat(); wakker();
}
static void op_tijd(double t, double tt) { pos = t; totaal = tt; if (stap < 3) return; if (klaar_met_film && t < tt - 2) { klaar_met_film = FALSE; speelstaat(); wakker(); } if (!sleept) { zelf = TRUE; gtk_range_set_range(GTK_RANGE(schuif), 0, MAX(1, tt)); gtk_range_set_value(GTK_RANGE(schuif), t); zelf = FALSE; tijd_toon(t); } }
static void op_pauze(gboolean s) { speelstaat(); wakker(); if (s) onthoud(); }
static void op_wacht(gboolean ja) { gtk_label_set_text(GTK_LABEL(filmregel), ja ? T("De verbinding is even te traag, de video wacht.", "The connection is too slow for a moment, the video waits.") : (const char *)g_object_get_data(G_OBJECT(filmregel), "tekst")); }
static void op_einde(void)
{
    klaar_met_film = TRUE; onthoud(); speelstaat(); wakker();
    /* a playlist goes on by itself, anything else stops */
    if (speelt && speelt->token) { Plek *l = lijst_van(speelt->token);
        int n = l ? zoekin(l->items, speelt->film->id) : -1; if (n >= 0 && n + 1 < (int)l->items->len) { Plek *p = plek_nieuw(P_FILM, ((Item *)l->items->pdata[n + 1])->id, NULL); p->film = item_ref(l->items->pdata[n + 1]); p->token = g_strdup(l->sleutel); if (nu() == speelt) { g_ptr_array_remove_index(weg, weg->len - 1); ga(p); } else { speel(p, 0); toon(); } plek_weg(p); } }
}
static void op_geenondertitel(void) { ondertitel = NULL; gtk_label_set_text(GTK_LABEL(filmregel), T("YouTube geeft deze ondertitels nu niet.", "YouTube does not hand out these subtitles right now.")); }
static const SpelerDoen SPELER = { op_stap, op_fout, op_tijd, op_pauze, op_wacht, op_einde, op_geenondertitel };
static char *opmaak(const char *t)   /* addresses become links, and so do times such as 1:23: those go to that place in the film */
{
    static GRegex *r; if (!r) r = g_regex_new("https?://[^\\s<>\"]+[^\\s<>\"'.,;:!?)\\]]|(?<![\\w:.,/-])(?:\\d{1,2}:)?[0-5]?\\d:[0-5]\\d(?![\\w:/-])", G_REGEX_OPTIMIZE, 0, NULL);
    GString *g = g_string_new(NULL); GMatchInfo *m; int begin = 0, a, b; g_regex_match(r, t, 0, &m);
    while (g_match_info_matches(m)) {
        g_match_info_fetch_pos(m, 0, &a, &b); char *x = g_markup_escape_text(t + begin, a - begin), *u = g_markup_escape_text(t + a, b - a);
        if (*u == 'h') g_string_append_printf(g, "%s<a href=\"%s\">%s</a>", x, u, u); else { int s = 0; for (char **d = g_strsplit(u, ":", -1), **e = d; ; e++) { if (!*e) { g_strfreev(d); break; } s = s * 60 + atoi(*e); } g_string_append_printf(g, "%s<a href=\"tijd:%d\">%s</a>", x, s, u); }
        g_free(x); g_free(u); begin = b; g_match_info_next(m, NULL);
    }
    char *x = g_markup_escape_text(t + begin, -1); g_string_append(g, x); g_free(x); g_match_info_free(m); return g_string_free(g, FALSE);
}
static void film_info(void)
{
    Plek *p = nu(); if (!p || p->soort != P_FILM) return;
    Lading *l = p->info; Item *f = p->film; gtk_label_set_text(GTK_LABEL(filmnaam), l && l->naam ? l->naam : f->titel ? f->titel : ""); gtk_label_set_text(GTK_LABEL(gtk_bin_get_child(GTK_BIN(filmkanaal))), f->kanaal ? f->kanaal : ""); gtk_widget_set_visible(filmkanaal, f->kanaal != NULL);
    GString *s = g_string_new(NULL); if (l) { const char *a[] = { l->gezien, l->datum }; for (int n = 0; n < 2; n++) if (a[n]) g_string_append_printf(s, "%s%s", s->len ? ", " : "", a[n]); } else if (f->regel) g_string_append(s, f->regel);
    gtk_label_set_text(GTK_LABEL(filmregel), s->str); g_object_set_data_full(G_OBJECT(filmregel), "tekst", g_string_free(s, FALSE), g_free); volgknop(filmvolg, f->kanaalid);
    char *t = opmaak(l && l->tekst ? l->tekst : ""); gtk_label_set_markup(GTK_LABEL(beschrijving), t); g_free(t); g_idle_add_full(G_PRIORITY_HIGH_IDLE, pasaan, NULL, NULL);
}
static void bij_film(Lading *l, const char *fout, gpointer d)
{
    Plek *p = d; p->bezig = FALSE;
    if (l) {
        p->info = lading_nieuw(); p->info->naam = g_strdup(l->naam); p->info->datum = g_strdup(l->datum); p->info->gezien = g_strdup(l->gezien); p->info->tekst = g_strdup(l->tekst); p->info->reactietoken = g_strdup(l->reactietoken); Item *f = p->film;
        if (!f->titel) f->titel = g_strdup(l->naam);
        if (!f->kanaal) f->kanaal = g_strdup(l->kanaal);
        if (!f->kanaalid) f->kanaalid = g_strdup(l->kanaalid);
        for (guint n = 0; n < l->items->len; n++) if (((Item *)l->items->pdata[n])->soort != KANAAL && zoekin(p->items, ((Item *)l->items->pdata[n])->id) < 0) g_ptr_array_add(p->items, item_ref(l->items->pdata[n]));
        merk(p->items);
    } else { g_free(p->rfout); p->rfout = g_strdup(fout); }
    if (p == nu()) { film_info(); reacties_zet(); raster_ververs(naast, FALSE); if (p->film->titel) gtk_window_set_title(GTK_WINDOW(venster), p->film->titel); }
    plek_weg(p);
}
static Plek *lijst_van(const char *id) { for (guint n = 0; id && n < weg->len; n++) { Plek *q = weg->pdata[n]; if (q->soort == P_LIJST && !strcmp(q->sleutel, id)) return q; } return NULL; }
static void rest_van_lijst(Plek *p) { Plek *l = lijst_van(p->token); int n = l ? zoekin(l->items, p->film->id) : -1; if (n >= 0) for (n++; n < (int)l->items->len; n++) g_ptr_array_add(p->items, item_ref(l->items->pdata[n])); }
static void speel(Plek *p, double vanaf)
{
    if (speelt != p) { onthoud(); plek_weg(speelt); speelt = plek_ref(p); }
    klaar_met_film = mislukt = FALSE; stap = 0; pos = vanaf; totaal = 0; ondertitel = NULL; zelf = TRUE; gtk_range_set_value(GTK_RANGE(schuif), 0); zelf = FALSE; gtk_label_set_text(GTK_LABEL(tijdtekst), ""); meld(NULL, FALSE);
    speler_speel(p->film->id, inst_int("hoogte", 720), vanaf, p->film->titel); speelstaat();
}
static void stop(void) { onthoud(); speler_stop(); stap = 0; plek_weg(speelt); speelt = NULL; wakker(); }

/* ---- comments: fetched only when that side is in sight, twenty at a time ---- */
#define VANZELF 200   /* so many come by scrolling; after that only with the button, because a G5 has to lay out all of them */
typedef struct { Plek *p; Reactie *r; GtkWidget *bak, *knop; } Antwoord;
static Plek *rvan; static guint rgetoond;   /* what stands in the list now */
static gboolean rzicht(void) { return gtk_widget_get_visible(rechts) && gtk_toggle_button_get_active(GTK_TOGGLE_BUTTON(tabreacties)); }
static GtkWidget *rknop(const char *t) { GtkWidget *k = gtk_button_new_with_label(t); gtk_style_context_add_class(gtk_widget_get_style_context(k), "kanaal"); gtk_style_context_add_class(gtk_widget_get_style_context(k), "rknop"); gtk_widget_set_halign(k, GTK_ALIGN_START); gtk_widget_set_focus_on_click(k, FALSE); return k; }
static void rtekst(GtkWidget *l, const char *t) { char *m = opmaak(t); gtk_label_set_markup(GTK_LABEL(l), m); g_free(m); }
static void op_meerlezen(GtkWidget *k, gpointer d) { rtekst(g_object_get_data(G_OBJECT(k), "tekst"), d); gtk_widget_hide(k); }
static void op_antwoorden(GtkWidget *k, gpointer d);
static void antwoord_weg(gpointer d, GClosure *c) { Antwoord *a = d; plek_weg(a->p); g_free(a); }
static GtkWidget *reactie_blok(Plek *p, Reactie *r, gboolean onder)
{
    GtkWidget *b = doos(TRUE, 3, 0), *l = tekst(NULL); if (onder) gtk_widget_set_margin_start(b, 18);
    GString *g = g_string_new(NULL); char *n = g_markup_escape_text(r->naam ? r->naam : "", -1), *t = g_markup_escape_text(r->tijd ? r->tijd : "", -1), *v = g_markup_escape_text(r->duimen ? r->duimen : "", -1);
    g_string_append_printf(g, "<b>%s</b><span alpha='72%%'>%s", n, r->maker ? T(" (maker)", " (creator)") : ""); if (r->vast) g_string_append(g, T(", vastgezet", ", pinned")); if (*t) g_string_append_printf(g, "  %s", t); if (*v) g_string_append_printf(g, ", %s %s", v, !strcmp(v, "1") ? "like" : "likes"); g_string_append(g, "</span>");
    gtk_label_set_markup(GTK_LABEL(l), g->str); gtk_label_set_ellipsize(GTK_LABEL(l), PANGO_ELLIPSIZE_END); in(b, l, FALSE); g_string_free(g, TRUE); g_free(n); g_free(t); g_free(v);
    l = tekst(NULL); gtk_label_set_line_wrap(GTK_LABEL(l), TRUE); gtk_label_set_line_wrap_mode(GTK_LABEL(l), PANGO_WRAP_WORD_CHAR); gtk_label_set_max_width_chars(GTK_LABEL(l), 40); gtk_label_set_selectable(GTK_LABEL(l), TRUE); gtk_widget_set_can_focus(l, FALSE); g_signal_connect(l, "activate-link", G_CALLBACK(oplink), NULL); in(b, l, FALSE);
    /* a long one begins with its first part */
    const char *e = r->tekst; int letters = 0, regels = 0; while (*e && letters < 420 && regels < 8) { if (*e == '\n') regels++; letters++; e = g_utf8_next_char(e); }
    if (strlen(e) > 60) { char *k = g_strndup(r->tekst, e - r->tekst), *u = g_strconcat(g_strchomp(k), "...", NULL); rtekst(l, u); g_free(k); g_free(u); GtkWidget *m = rknop(T("Meer lezen", "Read more")); g_object_set_data(G_OBJECT(m), "tekst", l); g_signal_connect_data(m, "clicked", G_CALLBACK(op_meerlezen), g_strdup(r->tekst), (GClosureNotify)g_free, 0); in(b, m, FALSE); } else rtekst(l, r->tekst);
    if (!onder && (r->token || r->onder->len)) {
        Antwoord *a = g_new0(Antwoord, 1); a->p = plek_ref(p); a->r = r; a->bak = doos(TRUE, 12, 0); gtk_widget_set_margin_top(a->bak, 6); a->knop = rknop(""); for (guint k = 0; k < r->onder->len; k++) in(a->bak, reactie_blok(p, r->onder->pdata[k], TRUE), FALSE);
        gtk_button_set_label(GTK_BUTTON(a->knop), r->onder->len ? T("Meer antwoorden", "More replies") : r->meer ? r->meer : T("Antwoorden", "Replies")); in(b, a->bak, FALSE); in(b, a->knop, FALSE); g_signal_connect_data(a->knop, "clicked", G_CALLBACK(op_antwoorden), a, antwoord_weg, 0);
        gtk_widget_show_all(b); gtk_widget_set_visible(a->bak, r->onder->len); gtk_widget_set_visible(a->knop, r->token != NULL);
    } else gtk_widget_show_all(b);
    return b;
}
/* the list may have gone to another film while the answers were on their way */
static void bij_antwoorden(Lading *l, const char *fout, gpointer d)
{
    Antwoord *a = d; Reactie *r = a->r; r->bezig = FALSE; guint n = r->onder->len;
    if (l) { g_free(r->token); r->token = g_strdup(l->reactietoken); while (l->reacties->len) g_ptr_array_add(r->onder, g_ptr_array_steal_index(l->reacties, 0)); }
    if (a->bak) { for (; n < r->onder->len; n++) in(a->bak, reactie_blok(a->p, r->onder->pdata[n], TRUE), FALSE); gtk_widget_set_visible(a->bak, r->onder->len); g_object_remove_weak_pointer(G_OBJECT(a->bak), (gpointer *)&a->bak); }
    if (a->knop) { gtk_button_set_label(GTK_BUTTON(a->knop), l ? T("Meer antwoorden", "More replies") : T("Dat lukte niet, nog eens proberen", "That failed, try again")); gtk_widget_set_visible(a->knop, r->token != NULL); g_object_remove_weak_pointer(G_OBJECT(a->knop), (gpointer *)&a->knop); }
    antwoord_weg(a, NULL);
}
static void op_antwoorden(GtkWidget *k, gpointer d)
{
    Antwoord *a = d; Reactie *r = a->r; if (r->bezig || !r->token) return;
    Antwoord *w = g_new0(Antwoord, 1); w->p = plek_ref(a->p); w->r = r; w->bak = a->bak; w->knop = a->knop; g_object_add_weak_pointer(G_OBJECT(w->bak), (gpointer *)&w->bak); g_object_add_weak_pointer(G_OBJECT(w->knop), (gpointer *)&w->knop);
    r->bezig = TRUE; gtk_button_set_label(GTK_BUTTON(k), T("Ophalen...", "Loading...")); char *t = g_strdup(r->token); dienst("next", "continuation", t, NULL, bij_antwoorden, w); g_free(t);
}
static void bij_reacties(Lading *l, const char *fout, gpointer d)
{
    Plek *p = d; p->rbezig = FALSE; g_clear_pointer(&p->rfout, g_free);
    if (l) { Lading *i = p->info; p->rklaar = TRUE; g_free(i->reactietoken); i->reactietoken = l->reacties->len ? g_strdup(l->reactietoken) : NULL; if (l->aantal) { g_free(i->aantal); i->aantal = g_strdup(l->aantal); } while (l->reacties->len) g_ptr_array_add(i->reacties, g_ptr_array_steal_index(l->reacties, 0)); praat("comments: %u", i->reacties->len); }
    else p->rfout = g_strdup(fout);
    if (p == nu()) reacties_zet();
    plek_weg(p);
}
static void reacties_haal(Plek *p)
{
    if (p->rbezig || p->bezig) return;
    if (!p->info) { p->bezig = TRUE; g_clear_pointer(&p->rfout, g_free); dienst("next", "videoId", p->film->id, NULL, bij_film, plek_ref(p)); }
    else if (p->info->reactietoken) { p->rbezig = TRUE; g_clear_pointer(&p->rfout, g_free); char *t = g_strdup(p->info->reactietoken); dienst("next", "continuation", t, NULL, bij_reacties, plek_ref(p)); g_free(t); }
}
static void reacties_zet(void)   /* may be called at any moment: does only what is still missing */
{
    Plek *p = nu(); if (!p || p->soort != P_FILM || !rzicht()) return;
    if (rvan != p) { gtk_container_foreach(GTK_CONTAINER(rlijst), (GtkCallback)(void *)gtk_widget_destroy, NULL); plek_weg(rvan); rvan = plek_ref(p); rgetoond = 0; gtk_adjustment_set_value(gtk_scrolled_window_get_vadjustment(GTK_SCROLLED_WINDOW(rrol)), 0); }
    if (!p->rklaar && !p->rfout) reacties_haal(p);
    Lading *l = p->info; if (l) for (; rgetoond < l->reacties->len; rgetoond++) in(rlijst, reactie_blok(p, l->reacties->pdata[rgetoond], FALSE), FALSE);
    gboolean bezig = p->bezig || p->rbezig, iets = l && l->reacties->len, meer = l && l->reactietoken;
    gtk_label_set_text(GTK_LABEL(raantal), p->rfout ? netfout(p->rfout) : iets ? l->aantal ? l->aantal : "" : bezig ? T("Reacties ophalen...", "Loading comments...") : T("Bij deze video staan geen reacties, of ze zijn uitgezet.", "This video has no comments, or they are turned off.")); gtk_widget_set_visible(raantal, *gtk_label_get_text(GTK_LABEL(raantal)));
    gtk_button_set_label(GTK_BUTTON(rmeer), p->rfout ? T("Opnieuw proberen", "Try again") : bezig ? T("Ophalen...", "Loading...") : T("Meer reacties", "More comments")); gtk_widget_set_visible(rmeer, p->rfout || (iets && meer));
}
static void op_rmeer(GtkWidget *w, gpointer d) { Plek *p = nu(); if (p && p->soort == P_FILM) { reacties_haal(p); reacties_zet(); } }
static void op_rrol(GtkAdjustment *a, gpointer d) { Plek *p = nu(); if (p && p == rvan && rzicht() && p->rklaar && !p->rfout && !p->rbezig && p->info->reacties->len < VANZELF && gtk_adjustment_get_value(a) > 0 && gtk_adjustment_get_value(a) + gtk_adjustment_get_page_size(a) * 2 > gtk_adjustment_get_upper(a)) op_rmeer(NULL, NULL); }
static void op_tab(GtkToggleButton *b, gpointer d)
{
    if (zelf) return;
    gboolean r = GPOINTER_TO_INT(d); zelf = TRUE; gtk_toggle_button_set_active(GTK_TOGGLE_BUTTON(tabhierna), !r); gtk_toggle_button_set_active(GTK_TOGGLE_BUTTON(tabreacties), r); zelf = FALSE;
    gtk_stack_set_visible_child_name(GTK_STACK(zijstapel), r ? "reacties" : "hierna"); reacties_zet();
}

/* ---- showing a page ---- */
static void vakje(GtkWidget *k, gboolean aan) { zelf = TRUE; gtk_toggle_button_set_active(GTK_TOGGLE_BUTTON(k), aan); zelf = FALSE; }
static void toon(void)
{
    Plek *p = nu(); if (!p) return;
    static Plek *was; gboolean film = p->soort == P_FILM; if (!film && mislukt) stop(); vul(p); gtk_widget_set_sensitive(terugknop, weg->len > 1); vakje(knopnieuw, p->soort == P_NIEUW); vakje(knopgekeken, p->soort == P_GEKEKEN);
    speler_beeld(film && p == speelt); gtk_widget_set_visible(strook, speelt && !film); if (speelt) gtk_label_set_text(GTK_LABEL(strooknaam), speelt->film->titel ? speelt->film->titel : "");
    if (was != p && !film) gtk_entry_set_text(GTK_ENTRY(zoekveld), p->soort == P_ZOEK ? p->sleutel : "");
    if (film) { gtk_stack_set_visible_child_name(GTK_STACK(stapel), "film"); film_info(); reacties_zet(); raster_zet(naast, p->items, p->bezig, 0); if (was != p) gtk_widget_grab_focus(beeld); }
    else {
        const char *n = p->soort == P_NIEUW ? T("Nieuw van kanalen die je volgt", "New from channels you follow") : p->soort == P_GEKEKEN ? T("Eerder bekeken", "Watched before") : p->soort == P_ZOEK ? NULL : p->naam;
        gboolean l = !p->bezig && !p->items->len; gtk_widget_set_visible(kop, n && !l); gtk_label_set_text(GTK_LABEL(kopnaam), n ? n : "");
        if (p->soort == P_KANAAL) volgknop(kopvolg, p->sleutel); else gtk_widget_hide(kopvolg);
        gtk_widget_set_visible(kopknop, p->soort == P_NIEUW || p->soort == P_GEKEKEN); gtk_button_set_label(GTK_BUTTON(kopknop), p->soort == P_NIEUW ? T("Kanalen", "Channels") : T("Lijst wissen", "Clear list"));
        gtk_stack_set_visible_child_name(GTK_STACK(stapel), l ? "leeg" : "raster"); gtk_widget_set_visible(leegknop, p->fout != NULL); gtk_widget_set_visible(leegplaat, p->soort == P_NIEUW && !p->fout);
        if (l) gtk_label_set_text(GTK_LABEL(leegtekst), p->fout ? netfout(p->fout) : p->soort == P_NIEUW ? T("Zoek hierboven een video of een kanaal.\nVan kanalen die je volgt, staan de nieuwste video's voortaan hier.", "Search for a video or a channel above.\nThe newest videos of channels you follow will be here from then on.") : p->soort == P_GEKEKEN ? T("Video's die je hebt bekeken, komen hier te staan. De lijst blijft op deze Mac.", "Videos you have watched will be listed here. The list stays on this Mac.") : p->soort == P_ZOEK ? T("Niets gevonden. Probeer andere woorden.", "Nothing found. Try other words.") : T("Hier staan geen video's.", "There are no videos here."));
        else if (was == p) raster_ververs(raster, p->bezig); else raster_zet(raster, p->items, p->bezig, p->boven);
    }
    gtk_window_set_title(GTK_WINDOW(venster), film && p->film->titel ? p->film->titel : "Cathode"); was = p; wakker();
}
static void verlaat(void) { Plek *p = nu(); if (p && p->soort != P_FILM) p->boven = raster_boven(raster); }
static void ga(Plek *p)
{
    verlaat(); g_ptr_array_add(weg, plek_ref(p)); if (weg->len > 40) g_ptr_array_remove_index(weg, 0);
    if (p->soort == P_FILM) { if (!p->info && !p->bezig) { p->bezig = TRUE; rest_van_lijst(p); dienst("next", "videoId", p->film->id, NULL, bij_film, plek_ref(p)); } if (speelt != p) { int k = zoekin(gekeken, p->film->id); Item *g = k >= 0 ? gekeken->pdata[k] : NULL; speel(p, g && g->pos > 30 && g->pos < g->totaal * .95 ? g->pos - 3 : 0); } }
    toon();
}
static void naar(PlekSoort s, const char *sleutel, const char *naam) { Plek *p = plek_nieuw(s, sleutel, naam); ga(p); plek_weg(p); }
static void volscherm(gboolean ja);
static void terug(void) { if (vol) { volscherm(FALSE); return; } if (weg->len < 2) return; verlaat(); g_ptr_array_remove_index(weg, weg->len - 1); Plek *p = nu(); if (p->soort == P_FILM && p != speelt) speel(p, 0); toon(); }
static void open_item(Item *i, guint n)
{
    if (i->soort == KANAAL) { naar(P_KANAAL, i->id, i->titel); return; } if (i->soort == LIJST) { naar(P_LIJST, i->id, i->titel); return; }
    if (speelt && !strcmp(speelt->film->id, i->id)) { if (nu() != speelt) ga(speelt); return; }
    Plek *p = plek_nieuw(P_FILM, i->id, NULL), *v = nu(); p->film = item_ref(i); if (v && v->soort == P_LIJST) p->token = g_strdup(v->sleutel); else if (v && v->soort == P_FILM && v->token) { Plek *l = lijst_van(v->token); if (l && zoekin(l->items, i->id) >= 0) p->token = g_strdup(v->token); } ga(p); plek_weg(p);
}
static void open_kanaal(Item *i) { if (i->kanaalid) naar(P_KANAAL, i->kanaalid, i->kanaal); }

/* an address of YouTube goes to the right page, any other text is a search */
static void vraag_om(const char *s0)
{
    praat("asked: %s", s0);
    char *s = g_strstrip(g_strdup(s0)); GRegex *r = g_regex_new("(?:youtube(?:-nocookie)?\\.com/(?:watch\\?(?:[^\\s]*&)?v=|shorts/|live/|embed/)|youtu\\.be/)([\\w-]{11})", 0, 0, NULL), *k = g_regex_new("youtube\\.com/channel/(UC[\\w-]{22})", 0, 0, NULL), *l = g_regex_new("youtube\\.com/playlist\\?(?:[^\\s]*&)?list=([\\w-]{13,79})", 0, 0, NULL); GMatchInfo *m, *m2, *m3; char *x;
    g_regex_match(r, s, 0, &m); g_regex_match(k, s, 0, &m2); g_regex_match(l, s, 0, &m3);
    if (g_match_info_matches(m)) { x = g_match_info_fetch(m, 1); Item *i = item_nieuw(VIDEO, x); open_item(i, 0); item_weg(i); g_free(x); }
    else if (g_match_info_matches(m2)) { x = g_match_info_fetch(m2, 1); naar(P_KANAAL, x, NULL); g_free(x); } else if (g_match_info_matches(m3)) { x = g_match_info_fetch(m3, 1); naar(P_LIJST, x, NULL); g_free(x); }
    else if (*s) { Plek *p = nu(); if (!p || p->soort != P_ZOEK || strcmp(p->sleutel, s) || p->fout) naar(P_ZOEK, s, NULL); raster_focus(raster); }
    g_match_info_free(m); g_match_info_free(m2); g_match_info_free(m3); g_regex_unref(r); g_regex_unref(k); g_regex_unref(l); g_free(s);
}

/* ---- menus ---- */
static Item *menuitem;
static void m_open(GtkMenuItem *w, gpointer d) { open_item(menuitem, 0); }
static void m_kanaal(GtkMenuItem *w, gpointer d) { open_kanaal(menuitem); }
static void m_volg(GtkMenuItem *w, gpointer d) { wissel_volg(menuitem->kanaalid, menuitem->soort == KANAAL ? menuitem->titel : menuitem->kanaal); }
static char *adres(Item *i) { return g_strdup_printf(i->soort == VIDEO ? "https://www.youtube.com/watch?v=%s" : i->soort == KANAAL ? "https://www.youtube.com/channel/%s" : "https://www.youtube.com/playlist?list=%s", i->id); }
static void m_kopie(GtkMenuItem *w, gpointer d) { char *a = adres(menuitem); gtk_clipboard_set_text(gtk_clipboard_get(GDK_SELECTION_CLIPBOARD), a, -1); g_free(a); }
static void browser(Item *i) { char *a = adres(i); GError *e = NULL; if (!gtk_show_uri_on_window(GTK_WINDOW(venster), a, GDK_CURRENT_TIME, &e)) { g_warning("%s", e->message); g_error_free(e); } g_free(a); }
static void m_browser(GtkMenuItem *w, gpointer d) { browser(menuitem); }
static void m_uit(GtkMenuItem *w, gpointer d) { int n = zoekin(gekeken, menuitem->id); if (n < 0) return; g_ptr_array_remove_index(gekeken, n); schrijf("gekeken.tsv", gekeken, TRUE); toon(); }
static GtkWidget *regel(GtkWidget *m, const char *t, GCallback c, gpointer d) { GtkWidget *w = gtk_menu_item_new_with_label(t); if (c) g_signal_connect(w, "activate", c, d); gtk_menu_shell_append(GTK_MENU_SHELL(m), w); return w; }
static GtkWidget *menu_nieuw(void) { static GtkWidget *m; if (m) gtk_widget_destroy(m); m = gtk_menu_new(); gtk_menu_attach_to_widget(GTK_MENU(m), venster, NULL); g_signal_connect(m, "destroy", G_CALLBACK(gtk_widget_destroyed), &m); return m; }
static void itemmenu(Item *i, guint n, GdkEvent *e)
{
    item_weg(menuitem); menuitem = item_ref(i); GtkWidget *m = menu_nieuw(); regel(m, i->soort == VIDEO ? T("Afspelen", "Play") : T("Openen", "Open"), G_CALLBACK(m_open), NULL);
    if (i->kanaalid) { if (i->soort == VIDEO) regel(m, T("Naar het kanaal", "Go to the channel"), G_CALLBACK(m_kanaal), NULL); regel(m, volg_ik(i->kanaalid) ? T("Kanaal niet meer volgen", "Unfollow channel") : T("Kanaal volgen", "Follow channel"), G_CALLBACK(m_volg), NULL); }
    gtk_menu_shell_append(GTK_MENU_SHELL(m), gtk_separator_menu_item_new()); regel(m, T("Link kopiëren", "Copy link"), G_CALLBACK(m_kopie), NULL); regel(m, T("Openen in de browser", "Open in the browser"), G_CALLBACK(m_browser), NULL);
    if (nu() && nu()->soort == P_GEKEKEN) regel(m, T("Uit deze lijst halen", "Remove from this list"), G_CALLBACK(m_uit), NULL);
    gtk_widget_show_all(m); gtk_menu_popup_at_pointer(GTK_MENU(m), e);
}
static void k_kies(GtkMenuItem *w, gpointer d) { Item *i = d; naar(P_KANAAL, i->id, i->titel); }
static int opnaam(gconstpointer a, gconstpointer b) { return g_utf8_collate((*(Item *const *)a)->titel, (*(Item *const *)b)->titel); }
static void op_kopknop(GtkWidget *w, gpointer d)
{
    if (nu()->soort == P_GEKEKEN) {
        GtkWidget *v = gtk_message_dialog_new(GTK_WINDOW(venster), GTK_DIALOG_MODAL, GTK_MESSAGE_QUESTION, GTK_BUTTONS_NONE, "%s", T("De lijst met bekeken video's wissen?", "Clear the list of watched videos?")); gtk_dialog_add_buttons(GTK_DIALOG(v), T("Annuleren", "Cancel"), GTK_RESPONSE_CANCEL, T("Lijst wissen", "Clear list"), GTK_RESPONSE_OK, NULL);
        if (gtk_dialog_run(GTK_DIALOG(v)) == GTK_RESPONSE_OK) { g_ptr_array_set_size(gekeken, 0); schrijf("gekeken.tsv", gekeken, TRUE); } gtk_widget_destroy(v); toon(); return; }
    GtkWidget *m = menu_nieuw(); g_ptr_array_sort(volgt, opnaam); for (guint n = 0; n < volgt->len; n++) { Item *i = volgt->pdata[n]; g_object_weak_ref(G_OBJECT(regel(m, i->titel, G_CALLBACK(k_kies), i)), (GWeakNotify)item_weg, item_ref(i)); }
    gtk_widget_show_all(m); gtk_menu_popup_at_widget(GTK_MENU(m), w, GDK_GRAVITY_SOUTH_EAST, GDK_GRAVITY_NORTH_EAST, NULL);
}
static void h_kies(GtkCheckMenuItem *w, gpointer d) { if (!gtk_check_menu_item_get_active(w)) return; g_key_file_set_integer(inst, "Cathode", "hoogte", GPOINTER_TO_INT(d)); inst_bewaar(); if (speelt && speler_keuzes()->hoogte != GPOINTER_TO_INT(d)) speel(speelt, speler_keuzes()->live ? 0 : pos); }
/* The dot stands at what is in sight, not at the wish: that one is kept for the next film. "activate" and not "toggled", so that the size with the dot can become the wish too. */
static void hoogtemenu(GtkWidget *w, gpointer d)
{
    static const int H[] = { 1080, 720, 480, 360, 240 }; GtkWidget *m = menu_nieuw(), *r = NULL; int nu = inst_int("hoogte", 720), max = 0; const Keuzes *k = speler_keuzes(); for (guint n = 0; n < k->hoogtes->len; n++) max = MAX(max, g_array_index(k->hoogtes, int, n));
    for (guint n = 0; n < G_N_ELEMENTS(H); n++) if (H[n] == k->hoogte) nu = k->hoogte;
    for (guint n = 0; n < G_N_ELEMENTS(H); n++) { char *t = H[n] != 1080 ? g_strdup_printf("%dp", H[n]) : k->snel ? g_strdup_printf(T("1080p  (%d beelden per seconde: te zwaar voor een G5)", "1080p  (%d frames per second: too heavy for a G5)"), k->snel) : g_strdup(T("1080p  (zwaar voor een G5)", "1080p  (heavy for a G5)")); r = gtk_radio_menu_item_new_with_label_from_widget(GTK_RADIO_MENU_ITEM(r), t); g_free(t); gtk_check_menu_item_set_active(GTK_CHECK_MENU_ITEM(r), H[n] == nu); if (max && H[n] > max && H[n] != nu) gtk_widget_set_sensitive(r, FALSE); g_signal_connect(r, "activate", G_CALLBACK(h_kies), GINT_TO_POINTER(H[n])); gtk_menu_shell_append(GTK_MENU_SHELL(m), r); }
    gtk_widget_show_all(m); gtk_menu_popup_at_widget(GTK_MENU(m), w, GDK_GRAVITY_NORTH_EAST, GDK_GRAVITY_SOUTH_EAST, NULL);
}
static void o_kies(GtkCheckMenuItem *w, gpointer d) { if (!gtk_check_menu_item_get_active(w)) return; ondertitel = d; speler_ondertitel(d); }
static void ccmenu(GtkWidget *w, gpointer d)
{
    GtkWidget *m = menu_nieuw(), *r = gtk_radio_menu_item_new_with_label(NULL, T("Geen ondertitels", "No subtitles")); GPtrArray *a = speler_keuzes()->ondertitels; gtk_check_menu_item_set_active(GTK_CHECK_MENU_ITEM(r), !ondertitel); g_signal_connect(r, "toggled", G_CALLBACK(o_kies), NULL); gtk_menu_shell_append(GTK_MENU_SHELL(m), r);
    for (guint n = 0; n < a->len; n++) { Ondertitel *o = a->pdata[n]; char *t = g_strdup_printf("%s%s", o->naam ? o->naam : o->taal, o->machine ? T(" (automatisch)", " (automatic)") : ""); r = gtk_radio_menu_item_new_with_label_from_widget(GTK_RADIO_MENU_ITEM(r), t); g_free(t); gtk_check_menu_item_set_active(GTK_CHECK_MENU_ITEM(r), o == ondertitel); g_signal_connect(r, "toggled", G_CALLBACK(o_kies), o); gtk_menu_shell_append(GTK_MENU_SHELL(m), r); }
    gtk_widget_show_all(m); gtk_menu_popup_at_widget(GTK_MENU(m), w, GDK_GRAVITY_NORTH_EAST, GDK_GRAVITY_SOUTH_EAST, NULL);
}

/* ---- buttons, keys and full screen ---- */
static void op_speel(void) { if (!speelt) return; if (klaar_met_film) { klaar_met_film = FALSE; speler_naar(0); speler_pauze(FALSE); speelstaat(); } else if (stap < 3) { if (mislukt) speel(speelt, pos); } else speler_pauze(!speler_staat()); }
static void sprong(double s) { if (stap == 3 && totaal > 0) { pos = CLAMP(pos + s, 0, totaal - 1); klaar_met_film = FALSE; speler_naar(pos); op_tijd(pos, totaal); } }
static void op_schuif(GtkRange *r, gpointer d) { if (zelf) return; double t = gtk_range_get_value(r); tijd_toon(t); if (!sleept && stap == 3) { pos = t; klaar_met_film = FALSE; speler_naar(t); speelstaat(); } }
static gboolean schuif_vast(GtkWidget *w, GdkEvent *e, gpointer d) { sleept = TRUE; return FALSE; }
static gboolean schuif_los(GtkWidget *w, GdkEvent *e, gpointer d) { if (sleept) { sleept = FALSE; op_schuif(GTK_RANGE(w), NULL); } return FALSE; }
static gboolean isstil;
static void geluidplaat(void) { int v = (int)gtk_range_get_value(GTK_RANGE(volumeschuif)); knopplaat(geluidknop, isstil || !v ? "audio-volume-muted-symbolic" : v < 40 ? "audio-volume-low-symbolic" : v < 75 ? "audio-volume-medium-symbolic" : "audio-volume-high-symbolic", isstil ? T("Geluid aan", "Sound on") : T("Geluid uit", "Sound off")); }
static void op_volume(GtkRange *r, gpointer d) { int v = (int)gtk_range_get_value(r); g_key_file_set_integer(inst, "Cathode", "volume", v); speler_volume(v); if (isstil && v) { isstil = FALSE; speler_stil(FALSE); } geluidplaat(); }
static void op_stil(void) { isstil = !isstil; speler_stil(isstil); geluidplaat(); }
static void muis(gboolean ja) { GdkWindow *g = gtk_widget_get_window(venster); GdkCursor *c = ja ? NULL : gdk_cursor_new_for_display(gdk_window_get_display(g), GDK_BLANK_CURSOR); gdk_window_set_cursor(g, c); gdk_window_set_cursor(gtk_widget_get_window(beeld), c); if (c) g_object_unref(c); }
static gboolean verstop(gpointer d) { verberg = 0; if (vol && !speler_staat()) { gtk_widget_hide(bedboven); muis(FALSE); } return G_SOURCE_REMOVE; }
static void wek(void)
{
    if (!vol) return;
    if (!gtk_widget_get_visible(bedboven)) { gtk_widget_show(bedboven); GdkWindow *g = gtk_widget_get_window(bedboven); if (g) { gdk_window_ensure_native(g); gdk_window_raise(g); } muis(TRUE); }
    if (verberg) g_source_remove(verberg);
    verberg = g_timeout_add(2500, verstop, NULL);
}
/* The bar over the film has an X window of its own, and there GTK draws every piece straight onto the screen: for some 50 ms of every half second only half a bar stood there. First everything in memory, then the screen in one go. */
static gboolean bedteken(GtkWidget *w, cairo_t *c, gpointer d) { cairo_push_group(c); GTK_WIDGET_GET_CLASS(w)->draw(w, c); cairo_pop_group_to_source(c); cairo_paint(c); return TRUE; }
static void volscherm(gboolean ja)
{
    if (ja == vol || (ja && (!nu() || nu()->soort != P_FILM))) return;
    vol = ja; gtk_widget_set_visible(balk, !ja); gtk_widget_set_visible(rechts, !ja); gtk_widget_set_visible(filmvak, !ja); gtk_widget_set_visible(tekstrol, !ja); g_idle_add_full(G_PRIORITY_HIGH_IDLE, pasaan, NULL, NULL); g_object_ref(bed); gtk_container_remove(GTK_CONTAINER(ja ? bedplek : bedboven), bed); gtk_container_add(GTK_CONTAINER(ja ? bedboven : bedplek), bed); g_object_unref(bed);
    GtkStyleContext *s = gtk_widget_get_style_context(bed); if (ja) gtk_style_context_add_class(s, "vol"); else gtk_style_context_remove_class(s, "vol");
    knopplaat(volknop, ja ? "view-restore-symbolic" : "view-fullscreen-symbolic", ja ? T("Venster", "Window") : T("Volledig scherm", "Full screen")); if (ja) { gtk_window_fullscreen(GTK_WINDOW(venster)); wek(); } else { if (verberg) { g_source_remove(verberg); verberg = 0; } gtk_widget_hide(bedboven); muis(TRUE); gtk_window_unfullscreen(GTK_WINDOW(venster)); reacties_zet(); }
}
static void op_vol(void) { volscherm(!vol); }
static gboolean op_beweeg(GtkWidget *w, GdkEvent *e, gpointer d) { static double x, y; double a, b; if (gdk_event_get_root_coords(e, &a, &b) && (fabs(a - x) > 2 || fabs(b - y) > 2)) { x = a; y = b; wek(); } return FALSE; }
static guint klik1; static gboolean enkel(gpointer d) { klik1 = 0; op_speel(); return G_SOURCE_REMOVE; }
static gboolean op_klik(GtkWidget *w, GdkEventButton *e, gpointer d)   /* once: pause; twice: full screen, without a pause in between */
{
    if (e->button != 1) return FALSE;
    gtk_widget_grab_focus(beeld); if (e->type == GDK_2BUTTON_PRESS) { if (klik1) { g_source_remove(klik1); klik1 = 0; } op_vol(); } else if (e->type == GDK_BUTTON_PRESS && !klik1) klik1 = g_timeout_add(260, enkel, NULL);
    return TRUE;
}
static void volume_bij(int s) { gtk_range_set_value(GTK_RANGE(volumeschuif), gtk_range_get_value(GTK_RANGE(volumeschuif)) + s); wek(); }
static gboolean op_rol(GtkWidget *w, GdkEventScroll *e, gpointer d) { double x, y; if (e->direction == GDK_SCROLL_UP) volume_bij(5); else if (e->direction == GDK_SCROLL_DOWN) volume_bij(-5); else if (gdk_event_get_scroll_deltas((GdkEvent *)e, &x, &y) && y) volume_bij(y < 0 ? 4 : -4); return TRUE; }
static gboolean op_toets(GtkWidget *w, GdkEventKey *e, gpointer d)
{
    gboolean ctrl = e->state & GDK_CONTROL_MASK, alt = e->state & GDK_MOD1_MASK, typt = gtk_window_get_focus(GTK_WINDOW(venster)) == zoekveld, film = nu() && nu()->soort == P_FILM; guint k = gdk_keyval_to_lower(e->keyval);
    if ((ctrl && (k == GDK_KEY_f || k == GDK_KEY_l)) || (!typt && k == GDK_KEY_slash)) { volscherm(FALSE); gtk_widget_grab_focus(zoekveld); return TRUE; }
    if (ctrl && (k == GDK_KEY_w || k == GDK_KEY_q)) { gtk_window_close(GTK_WINDOW(venster)); return TRUE; }
    if (ctrl && k == GDK_KEY_r) { Plek *p = nu(); if (p && !p->bezig && !film && p->soort != P_GEKEKEN) { p->klaar = FALSE; g_ptr_array_set_size(p->items, 0); toon(); } return TRUE; }
    if ((alt && k == GDK_KEY_Left) || (ctrl && k == GDK_KEY_bracketleft)) { terug(); return TRUE; }
    if (k == GDK_KEY_F11) { op_vol(); return TRUE; }
    if (k == GDK_KEY_AudioPlay || k == GDK_KEY_AudioPause) { op_speel(); return TRUE; }
    if (k == GDK_KEY_Escape) { if (typt && !vol) { if (film) gtk_widget_grab_focus(beeld); else raster_focus(raster); } else terug(); return TRUE; }
    if (typt || ctrl || alt || !speelt) return FALSE;
    if (k == GDK_KEY_space || k == GDK_KEY_k) { GtkWidget *f = gtk_window_get_focus(GTK_WINDOW(venster)); if (k == GDK_KEY_space && GTK_IS_BUTTON(f)) return FALSE; op_speel(); wek(); return TRUE; }
    if (k == GDK_KEY_m) { op_stil(); wek(); return TRUE; }
    if (!film) return FALSE;
    GtkWidget *f = gtk_window_get_focus(GTK_WINDOW(venster)); gboolean opbeeld = f == beeld || !f || GTK_IS_BUTTON(f) || f == schuif;   /* the arrows belong to the list when that has the focus */
    switch (k) {
        case GDK_KEY_f: op_vol(); return TRUE; case GDK_KEY_j: sprong(-10); wek(); return TRUE; case GDK_KEY_l: sprong(10); wek(); return TRUE;
        case GDK_KEY_Left: if (!opbeeld) return FALSE; sprong(-5); wek(); return TRUE; case GDK_KEY_Right: if (!opbeeld) return FALSE; sprong(5); wek(); return TRUE;
        case GDK_KEY_Up: if (!opbeeld) return FALSE; volume_bij(5); return TRUE; case GDK_KEY_Down: if (!opbeeld) return FALSE; volume_bij(-5); return TRUE; }
    return FALSE;
}
static void op_zoek(GtkEntry *e, gpointer d) { vraag_om(gtk_entry_get_text(e)); }
static void op_nieuw(GtkToggleButton *b, gpointer d) { if (zelf) return; PlekSoort s = GPOINTER_TO_INT(d); if (nu() && nu()->soort == s) { if (s == P_NIEUW && !nu()->bezig) { nu()->klaar = FALSE; g_ptr_array_set_size(nu()->items, 0); } toon(); } else naar(s, "", NULL); }
static void op_opnieuw(GtkWidget *w, gpointer d) { Plek *p = nu(); p->klaar = FALSE; toon(); }
static void op_volg(GtkWidget *w, gpointer d) { Plek *p = nu(); if (p->soort == P_KANAAL) wissel_volg(p->sleutel, p->naam); else if (p->soort == P_FILM) wissel_volg(p->film->kanaalid, p->film->kanaal ? p->film->kanaal : T("Kanaal", "Channel")); }
static void op_filmkanaal(GtkWidget *w, gpointer d) { if (nu()->soort == P_FILM) open_kanaal(nu()->film); }
static void op_strook(GtkWidget *w, gpointer d) { if (speelt) ga(speelt); }
static void op_stop(GtkWidget *w, gpointer d) { stop(); toon(); }
static void op_browser(GtkWidget *w, gpointer d) { if (speelt) { speler_pauze(TRUE); browser(speelt->film); } }
static gboolean oplink(GtkLabel *l, const char *u, gpointer d) { static GRegex *r; if (!r) r = g_regex_new("youtu\\.be/|youtube\\.com/(watch|shorts/|live/|channel/|playlist)", G_REGEX_OPTIMIZE, 0, NULL); if (g_str_has_prefix(u, "tijd:")) { double s = atoi(u + 5); if (stap == 3 && s < totaal) { sprong(s - pos); speelstaat(); } return TRUE; } if (!g_regex_match(r, u, 0, NULL)) return FALSE; vraag_om(u); return TRUE; }
static gboolean smal(GtkWidget *w, GdkEventConfigure *e, gpointer d) { gboolean s = e->width < 860; if (!vol && gtk_widget_get_visible(rechts) == s) { gtk_widget_set_visible(rechts, !s); reacties_zet(); } return FALSE; }
static gboolean bewaar(gpointer d) { if (speelt && !speler_staat() && !klaar_met_film) onthoud(); return G_SOURCE_CONTINUE; }
static gboolean dicht(GtkWidget *w, GdkEvent *e, gpointer d) { int b, h; if (!vol) { gtk_window_get_size(GTK_WINDOW(w), &b, &h); g_key_file_set_integer(inst, "Cathode", "breed", b); g_key_file_set_integer(inst, "Cathode", "hoog", h); } inst_bewaar(); stop(); speler_dicht(); return FALSE; }

/* The film gets as much height as its width asks for, as long as the title below still fits; the description takes the rest. In a GtkLayout, so that the size of now is not the smallest size of the window. */
static gboolean pasaan(gpointer d)
{
    int b = gtk_widget_get_allocated_width(links), h = gtk_widget_get_allocated_height(links), nodig, rest = 0; if (b < 2 || h < 2) return G_SOURCE_REMOVE;
    if (!vol) { gtk_widget_get_preferred_height(bedplek, NULL, &nodig); rest = nodig; gtk_widget_get_preferred_height_for_width(filmvak, b, NULL, &nodig); rest += nodig; }
    gtk_widget_set_size_request(kolom, b, h); gtk_widget_set_size_request(overlay, b, vol ? h : MAX(120, MIN((b * 9 + 15) / 16, h - rest))); return G_SOURCE_REMOVE;
}
static void op_links(GtkWidget *w, GdkRectangle *a, gpointer d) { static int b, h; static gboolean v; if (a->width == b && a->height == h && v == vol) return; b = a->width; h = a->height; v = vol; g_idle_add_full(G_PRIORITY_HIGH_IDLE, pasaan, NULL, NULL); }

/* ---- building the window ---- */
static const RasterDoen RASTER = { open_item, open_kanaal, itemmenu, meer, haal }, NAAST = { open_item, open_kanaal, itemmenu, NULL, haal };
static GtkWidget *knop(const char *plaat, const char *tip, GCallback c) { GtkWidget *k = gtk_button_new(); gtk_button_set_image(GTK_BUTTON(k), gtk_image_new_from_icon_name(plaat, GTK_ICON_SIZE_MENU)); gtk_button_set_relief(GTK_BUTTON(k), GTK_RELIEF_NONE); gtk_widget_set_tooltip_text(k, tip); atk_object_set_name(gtk_widget_get_accessible(k), tip); if (c) g_signal_connect(k, "clicked", c, NULL); gtk_widget_set_valign(k, GTK_ALIGN_CENTER); gtk_widget_set_focus_on_click(k, FALSE); return k; }   /* after a click the keys keep belonging to the film */
static GtkWidget *tekst(const char *klas) { GtkWidget *l = gtk_label_new(NULL); gtk_label_set_xalign(GTK_LABEL(l), 0); if (klas) gtk_style_context_add_class(gtk_widget_get_style_context(l), klas); return l; }
static GtkWidget *doos(gboolean staand, int ruim, int rand) { GtkWidget *b = gtk_box_new(staand ? GTK_ORIENTATION_VERTICAL : GTK_ORIENTATION_HORIZONTAL, ruim); g_object_set(b, "margin-start", rand, "margin-end", rand, NULL); return b; }
static void in(GtkWidget *b, GtkWidget *w, gboolean groei) { gtk_box_pack_start(GTK_BOX(b), w, groei, groei, 0); }
static void bouw(void)
{
    GtkCssProvider *css = gtk_css_provider_new(); gtk_css_provider_load_from_data(css, ".paginakop { font-size: 17px; font-weight: 600 } .filmnaam { font-size: 16px; font-weight: 600 } .zwart { background: #000 } .melding { color: #f5f5f7; font-size: 14px } .dim { opacity: .82 } label link { color: mix(@theme_selected_bg_color, @theme_fg_color, .42) } .bed scale trough { background-color: alpha(currentColor, .24) } .tijd { font-feature-settings: 'tnum' } .bed { padding: 4px 10px }"
        " .bed.vol { background: #16171a; color: #f5f5f7 } .bed.vol button, .bed.vol label, .bed.vol image { color: #f5f5f7 } .kanaal { padding: 0; min-height: 0; border: none; background: none; box-shadow: none } .kanaal label { font-weight: 500 } .rknop label { color: mix(@theme_selected_bg_color, @theme_fg_color, .42) } .strook { padding: 5px 12px; border-top: 1px solid alpha(currentColor, .14) }", -1, NULL);
    gtk_style_context_add_provider_for_screen(gdk_screen_get_default(), GTK_STYLE_PROVIDER(css), GTK_STYLE_PROVIDER_PRIORITY_APPLICATION); g_object_unref(css);
    venster = gtk_application_window_new(app); gtk_window_set_title(GTK_WINDOW(venster), "Cathode"); gtk_window_set_icon_name(GTK_WINDOW(venster), "anodizedos-cathode"); gtk_window_set_default_size(GTK_WINDOW(venster), inst_int("breed", 1120), inst_int("hoog", 760));
    GtkWidget *alles = doos(TRUE, 0, 0), *b, *w; gtk_container_add(GTK_CONTAINER(venster), alles);
    balk = doos(FALSE, 10, 12); gtk_widget_set_margin_top(balk, 10); gtk_widget_set_margin_bottom(balk, 10); in(alles, balk, FALSE); terugknop = knop("go-previous-symbolic", T("Terug", "Back"), G_CALLBACK(terug)); in(balk, terugknop, FALSE);
    b = doos(FALSE, 0, 0); gtk_style_context_add_class(gtk_widget_get_style_context(b), "linked"); knopnieuw = gtk_toggle_button_new_with_label(T("Nieuw", "New")); knopgekeken = gtk_toggle_button_new_with_label(T("Bekeken", "Watched")); g_signal_connect(knopnieuw, "toggled", G_CALLBACK(op_nieuw), GINT_TO_POINTER(P_NIEUW)); g_signal_connect(knopgekeken, "toggled", G_CALLBACK(op_nieuw), GINT_TO_POINTER(P_GEKEKEN)); in(b, knopnieuw, FALSE); in(b, knopgekeken, FALSE); in(balk, b, FALSE);
    zoekveld = gtk_search_entry_new(); gtk_entry_set_placeholder_text(GTK_ENTRY(zoekveld), T("Zoek op YouTube of plak een link", "Search YouTube or paste a link")); g_signal_connect(zoekveld, "activate", G_CALLBACK(op_zoek), NULL); in(balk, zoekveld, TRUE);
    stapel = gtk_stack_new(); in(alles, stapel, TRUE);
    b = doos(TRUE, 0, 0); kop = doos(FALSE, 10, 22); gtk_widget_set_margin_top(kop, 8); kopnaam = tekst("paginakop"); gtk_label_set_ellipsize(GTK_LABEL(kopnaam), PANGO_ELLIPSIZE_END); in(kop, kopnaam, TRUE); kopvolg = gtk_button_new_with_label(""); g_signal_connect(kopvolg, "clicked", G_CALLBACK(op_volg), NULL); in(kop, kopvolg, FALSE); kopknop = gtk_button_new_with_label(""); g_signal_connect(kopknop, "clicked", G_CALLBACK(op_kopknop), NULL); in(kop, kopknop, FALSE); in(b, kop, FALSE);
    raster = raster_nieuw(FALSE, &RASTER); in(b, raster_widget(raster), TRUE); gtk_stack_add_named(GTK_STACK(stapel), b, "raster");
    b = doos(TRUE, 16, 40); gtk_widget_set_valign(b, GTK_ALIGN_CENTER); leegplaat = gtk_image_new_from_icon_name("anodizedos-cathode", GTK_ICON_SIZE_DIALOG); gtk_image_set_pixel_size(GTK_IMAGE(leegplaat), 112); in(b, leegplaat, FALSE); leegtekst = gtk_label_new(NULL); gtk_label_set_justify(GTK_LABEL(leegtekst), GTK_JUSTIFY_CENTER); gtk_label_set_line_wrap(GTK_LABEL(leegtekst), TRUE); gtk_label_set_max_width_chars(GTK_LABEL(leegtekst), 64); in(b, leegtekst, FALSE); leegknop = gtk_button_new_with_label(T("Opnieuw proberen", "Try again")); gtk_widget_set_halign(leegknop, GTK_ALIGN_CENTER); g_signal_connect(leegknop, "clicked", G_CALLBACK(op_opnieuw), NULL); in(b, leegknop, FALSE); gtk_stack_add_named(GTK_STACK(stapel), b, "leeg");
    /* the film page */
    b = doos(FALSE, 0, 0); links = gtk_layout_new(NULL, NULL); in(b, links, TRUE); kolom = doos(TRUE, 0, 0); gtk_layout_put(GTK_LAYOUT(links), kolom, 0, 0); g_signal_connect(links, "size-allocate", G_CALLBACK(op_links), NULL); overlay = gtk_overlay_new(); gtk_style_context_add_class(gtk_widget_get_style_context(overlay), "zwart"); in(kolom, overlay, FALSE); beeld = gtk_drawing_area_new(); gtk_style_context_add_class(gtk_widget_get_style_context(beeld), "zwart"); gtk_widget_set_can_focus(beeld, TRUE);
    gtk_widget_add_events(beeld, GDK_BUTTON_PRESS_MASK | GDK_POINTER_MOTION_MASK | GDK_SCROLL_MASK | GDK_SMOOTH_SCROLL_MASK); g_signal_connect(beeld, "button-press-event", G_CALLBACK(op_klik), NULL); g_signal_connect(beeld, "motion-notify-event", G_CALLBACK(op_beweeg), NULL); g_signal_connect(beeld, "scroll-event", G_CALLBACK(op_rol), NULL); atk_object_set_name(gtk_widget_get_accessible(beeld), T("Video", "Video")); gtk_container_add(GTK_CONTAINER(overlay), beeld);
    melding = gtk_event_box_new(); gtk_style_context_add_class(gtk_widget_get_style_context(melding), "zwart"); w = doos(TRUE, 16, 30); gtk_widget_set_valign(w, GTK_ALIGN_CENTER); buis = gtk_drawing_area_new(); gtk_widget_set_size_request(buis, 300, 60); g_signal_connect(buis, "draw", G_CALLBACK(buis_teken), NULL); in(w, buis, FALSE); meldtekst = gtk_label_new(NULL); gtk_style_context_add_class(gtk_widget_get_style_context(meldtekst), "melding"); gtk_label_set_line_wrap(GTK_LABEL(meldtekst), TRUE); gtk_label_set_justify(GTK_LABEL(meldtekst), GTK_JUSTIFY_CENTER); gtk_label_set_max_width_chars(GTK_LABEL(meldtekst), 56); in(w, meldtekst, FALSE);
    meldknop = gtk_button_new_with_label(T("Openen in de browser", "Open in the browser")); gtk_widget_set_halign(meldknop, GTK_ALIGN_CENTER); g_signal_connect(meldknop, "clicked", G_CALLBACK(op_browser), NULL); in(w, meldknop, FALSE); gtk_container_add(GTK_CONTAINER(melding), w); gtk_overlay_add_overlay(GTK_OVERLAY(overlay), melding);
    bedboven = gtk_event_box_new(); gtk_widget_set_valign(bedboven, GTK_ALIGN_END); gtk_overlay_add_overlay(GTK_OVERLAY(overlay), bedboven); gtk_widget_add_events(bedboven, GDK_POINTER_MOTION_MASK); g_signal_connect(bedboven, "motion-notify-event", G_CALLBACK(op_beweeg), NULL); g_signal_connect(bedboven, "draw", G_CALLBACK(bedteken), NULL);
    bedplek = doos(TRUE, 0, 0); in(kolom, bedplek, FALSE); bed = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 6); gtk_style_context_add_class(gtk_widget_get_style_context(bed), "bed"); gtk_container_add(GTK_CONTAINER(bedplek), bed);
    speelknop = knop("media-playback-pause-symbolic", "", G_CALLBACK(op_speel)); in(bed, speelknop, FALSE); tijdtekst = tekst("tijd"); gtk_label_set_width_chars(GTK_LABEL(tijdtekst), 13); in(bed, tijdtekst, FALSE); schuif = gtk_scale_new_with_range(GTK_ORIENTATION_HORIZONTAL, 0, 1, 1); gtk_scale_set_draw_value(GTK_SCALE(schuif), FALSE); gtk_range_set_increments(GTK_RANGE(schuif), 5, 30); atk_object_set_name(gtk_widget_get_accessible(schuif), T("Plaats in de video", "Place in the video")); g_signal_connect(schuif, "value-changed", G_CALLBACK(op_schuif), NULL); g_signal_connect(schuif, "button-press-event", G_CALLBACK(schuif_vast), NULL); g_signal_connect_after(schuif, "button-release-event", G_CALLBACK(schuif_los), NULL); g_signal_connect(schuif, "button-release-event", G_CALLBACK(schuif_los), NULL); in(bed, schuif, TRUE);
    geluidknop = knop("audio-volume-high-symbolic", "", G_CALLBACK(op_stil)); in(bed, geluidknop, FALSE); volumeschuif = gtk_scale_new_with_range(GTK_ORIENTATION_HORIZONTAL, 0, 100, 5); gtk_scale_set_draw_value(GTK_SCALE(volumeschuif), FALSE); gtk_widget_set_size_request(volumeschuif, 92, -1); atk_object_set_name(gtk_widget_get_accessible(volumeschuif), T("Volume", "Volume")); int v = inst_int("volume", 100); g_signal_connect(volumeschuif, "value-changed", G_CALLBACK(op_volume), NULL); gtk_range_set_value(GTK_RANGE(volumeschuif), v); if (!v) op_volume(GTK_RANGE(volumeschuif), NULL); in(bed, volumeschuif, FALSE);
    ccknop = knop("media-view-subtitles-symbolic", T("Ondertitels", "Subtitles"), G_CALLBACK(ccmenu)); in(bed, ccknop, FALSE); hoogteknop = gtk_button_new_with_label("720p"); gtk_button_set_relief(GTK_BUTTON(hoogteknop), GTK_RELIEF_NONE); gtk_widget_set_valign(hoogteknop, GTK_ALIGN_CENTER); gtk_widget_set_focus_on_click(hoogteknop, FALSE); gtk_widget_set_tooltip_text(hoogteknop, T("Beeldkwaliteit", "Picture quality")); g_signal_connect(hoogteknop, "clicked", G_CALLBACK(hoogtemenu), NULL); in(bed, hoogteknop, FALSE); volknop = knop("view-fullscreen-symbolic", T("Volledig scherm", "Full screen"), G_CALLBACK(op_vol)); in(bed, volknop, FALSE);
    filmvak = doos(TRUE, 4, 16); gtk_widget_set_margin_top(filmvak, 8); gtk_widget_set_margin_bottom(filmvak, 14); filmnaam = tekst("filmnaam"); gtk_label_set_ellipsize(GTK_LABEL(filmnaam), PANGO_ELLIPSIZE_END); gtk_label_set_line_wrap(GTK_LABEL(filmnaam), TRUE); gtk_label_set_lines(GTK_LABEL(filmnaam), 2); gtk_label_set_selectable(GTK_LABEL(filmnaam), FALSE); in(filmvak, filmnaam, FALSE);
    w = doos(FALSE, 12, 0); GtkWidget *t = doos(TRUE, 2, 0); filmkanaal = gtk_button_new(); gtk_container_add(GTK_CONTAINER(filmkanaal), tekst(NULL)); gtk_label_set_ellipsize(GTK_LABEL(gtk_bin_get_child(GTK_BIN(filmkanaal))), PANGO_ELLIPSIZE_END); gtk_style_context_add_class(gtk_widget_get_style_context(filmkanaal), "kanaal"); gtk_widget_set_halign(filmkanaal, GTK_ALIGN_START); g_signal_connect(filmkanaal, "clicked", G_CALLBACK(op_filmkanaal), NULL); in(t, filmkanaal, FALSE); filmregel = tekst("dim-label"); gtk_label_set_ellipsize(GTK_LABEL(filmregel), PANGO_ELLIPSIZE_END); in(t, filmregel, FALSE); in(w, t, TRUE); filmvolg = gtk_button_new_with_label(""); gtk_widget_set_valign(filmvolg, GTK_ALIGN_CENTER); g_signal_connect(filmvolg, "clicked", G_CALLBACK(op_volg), NULL); in(w, filmvolg, FALSE); in(filmvak, w, FALSE); in(kolom, filmvak, FALSE);
    beschrijving = tekst("dim"); gtk_label_set_line_wrap(GTK_LABEL(beschrijving), TRUE); gtk_label_set_line_wrap_mode(GTK_LABEL(beschrijving), PANGO_WRAP_WORD_CHAR); gtk_label_set_yalign(GTK_LABEL(beschrijving), 0); gtk_label_set_max_width_chars(GTK_LABEL(beschrijving), 90); gtk_label_set_selectable(GTK_LABEL(beschrijving), TRUE); gtk_widget_set_can_focus(beschrijving, FALSE); g_object_set(beschrijving, "margin-start", 16, "margin-end", 16, "margin-bottom", 14, NULL); g_signal_connect(beschrijving, "activate-link", G_CALLBACK(oplink), NULL);
    tekstrol = gtk_scrolled_window_new(NULL, NULL); gtk_scrolled_window_set_policy(GTK_SCROLLED_WINDOW(tekstrol), GTK_POLICY_NEVER, GTK_POLICY_AUTOMATIC); gtk_container_add(GTK_CONTAINER(tekstrol), beschrijving); in(kolom, tekstrol, TRUE);
    rechts = doos(TRUE, 0, 0); gtk_widget_set_size_request(rechts, 384, -1); w = doos(FALSE, 0, 12); g_object_set(w, "margin-top", 2, "margin-bottom", 8, NULL); gtk_style_context_add_class(gtk_widget_get_style_context(w), "linked"); tabhierna = gtk_toggle_button_new_with_label(T("Hierna", "Up next")); tabreacties = gtk_toggle_button_new_with_label(T("Reacties", "Comments")); gtk_toggle_button_set_active(GTK_TOGGLE_BUTTON(tabhierna), TRUE); gtk_widget_set_focus_on_click(tabhierna, FALSE); gtk_widget_set_focus_on_click(tabreacties, FALSE); g_signal_connect(tabhierna, "toggled", G_CALLBACK(op_tab), GINT_TO_POINTER(0)); g_signal_connect(tabreacties, "toggled", G_CALLBACK(op_tab), GINT_TO_POINTER(1)); in(w, tabhierna, FALSE); in(w, tabreacties, FALSE); in(rechts, w, FALSE);
    zijstapel = gtk_stack_new(); gtk_stack_set_hhomogeneous(GTK_STACK(zijstapel), FALSE); in(rechts, zijstapel, TRUE); naast = raster_nieuw(TRUE, &NAAST); gtk_stack_add_named(GTK_STACK(zijstapel), raster_widget(naast), "hierna");
    rrol = gtk_scrolled_window_new(NULL, NULL); gtk_scrolled_window_set_policy(GTK_SCROLLED_WINDOW(rrol), GTK_POLICY_NEVER, GTK_POLICY_AUTOMATIC); t = doos(TRUE, 14, 14); gtk_widget_set_margin_bottom(t, 16); gtk_container_add(GTK_CONTAINER(rrol), t); raantal = tekst("dim-label"); gtk_label_set_line_wrap(GTK_LABEL(raantal), TRUE); gtk_label_set_max_width_chars(GTK_LABEL(raantal), 40); in(t, raantal, FALSE); rlijst = doos(TRUE, 18, 0); in(t, rlijst, FALSE); rmeer = gtk_button_new_with_label(""); gtk_widget_set_focus_on_click(rmeer, FALSE); gtk_widget_set_halign(rmeer, GTK_ALIGN_START); g_signal_connect(rmeer, "clicked", G_CALLBACK(op_rmeer), NULL); in(t, rmeer, FALSE); g_signal_connect(gtk_scrolled_window_get_vadjustment(GTK_SCROLLED_WINDOW(rrol)), "value-changed", G_CALLBACK(op_rrol), NULL); gtk_stack_add_named(GTK_STACK(zijstapel), rrol, "reacties"); in(b, rechts, FALSE); gtk_stack_add_named(GTK_STACK(stapel), b, "film");
    /* what goes on playing while the owner looks further */
    strook = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 8); gtk_style_context_add_class(gtk_widget_get_style_context(strook), "strook"); strookknop = knop("media-playback-pause-symbolic", "", G_CALLBACK(op_speel)); in(strook, strookknop, FALSE); w = gtk_button_new(); gtk_button_set_relief(GTK_BUTTON(w), GTK_RELIEF_NONE); strooknaam = tekst(NULL); gtk_label_set_ellipsize(GTK_LABEL(strooknaam), PANGO_ELLIPSIZE_END); gtk_container_add(GTK_CONTAINER(w), strooknaam); gtk_widget_set_tooltip_text(w, T("Terug naar de video", "Back to the video")); g_signal_connect(w, "clicked", G_CALLBACK(op_strook), NULL); in(strook, w, TRUE); in(strook, knop("window-close-symbolic", T("Stoppen", "Stop"), G_CALLBACK(op_stop)), FALSE); in(alles, strook, FALSE);
    g_signal_connect(venster, "key-press-event", G_CALLBACK(op_toets), NULL); g_signal_connect(venster, "delete-event", G_CALLBACK(dicht), NULL); g_signal_connect(venster, "configure-event", G_CALLBACK(smal), NULL);
    speler_begin(beeld, &SPELER); geluidplaat(); gtk_widget_show_all(alles); gtk_widget_hide(bedboven); gtk_widget_hide(strook); gtk_widget_hide(kopvolg); gtk_widget_hide(meldknop); gtk_widget_hide(meldtekst); gtk_widget_hide(rmeer);
}
static gboolean warm(gpointer d) { speler_warm(); return G_SOURCE_REMOVE; }
static int op_opdracht(GApplication *a, GApplicationCommandLine *c, gpointer d)
{
    int n; char **v = g_application_command_line_get_arguments(c, &n); gboolean eerste = !venster;
    if (eerste) { bouw(); naar(P_NIEUW, "", NULL); if (n < 2) gtk_widget_grab_focus(zoekveld); g_timeout_add(400, warm, NULL); bewaartik = g_timeout_add_seconds(60, bewaar, NULL); }
    gtk_window_present(GTK_WINDOW(venster)); if (n > 1) { char *s = g_strjoinv(" ", v + 1); vraag_om(s); g_free(s); }
    g_strfreev(v); return 0;
}
static void begin(GApplication *a, gpointer d)
{
    datamap = g_build_filename(g_get_user_data_dir(), "cathode", NULL); g_mkdir_with_parents(datamap, 0700); beeldmap = g_build_filename(g_get_user_cache_dir(), "cathode", NULL); g_mkdir_with_parents(beeldmap, 0700); g_thread_unref(g_thread_new("opruimen", opruimen, NULL)); instpad = g_build_filename(g_get_user_config_dir(), "cathode.ini", NULL); g_mkdir_with_parents(g_get_user_config_dir(), 0700);
    inst = g_key_file_new(); g_key_file_load_from_file(inst, instpad, 0, NULL); volgt = lees("volgt.tsv", FALSE); gekeken = lees("gekeken.tsv", TRUE); weg = g_ptr_array_new_with_free_func((GDestroyNotify)plek_weg);
    net = soup_session_new_with_options("user-agent", AGENT, "timeout", 20, "max-conns-per-host", 6, NULL);
}
int main(int n, char **a)
{
    const char *t = g_getenv("LC_ALL"); if (!t || !*t) t = g_getenv("LC_MESSAGES"); if (!t || !*t) t = g_getenv("LANG"); if (!t) t = "en";
    nl = g_str_has_prefix(t, "nl"); gboolean taal = strlen(t) >= 5 && t[2] == '_' && g_ascii_isalpha(t[0]) && g_ascii_isalpha(t[1]) && g_ascii_isalpha(t[3]) && g_ascii_isalpha(t[4]); hl = taal ? g_ascii_strdown(t, 2) : g_strdup("en"); gl = taal ? g_ascii_strup(t + 3, 2) : g_strdup("US");
    g_setenv("GDK_BACKEND", "x11", TRUE); g_set_prgname("cathode"); g_set_application_name("Cathode"); app = gtk_application_new("org.anodizedos.Cathode", G_APPLICATION_HANDLES_COMMAND_LINE);
    g_signal_connect(app, "startup", G_CALLBACK(begin), NULL); g_signal_connect(app, "command-line", G_CALLBACK(op_opdracht), NULL); int s = g_application_run(G_APPLICATION(app), n, a); g_object_unref(app); return s;
}
