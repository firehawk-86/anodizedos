/* ontleed.c: YouTube's answers (JSON of its own data service, RSS of a channel) -> Lading. Knows nothing of windows or
 * the network, so that it can run in a thread and be tested by itself (proef.c). It looks for the names of the parts
 * wherever they are, because the way they are packed changes now and then. */
#include "ontleed.h"
#include <json-glib/json-glib.h>
#include <string.h>

gboolean nl = FALSE;

static gboolean tekens(const char *s) { for (; *s; s++) if (!g_ascii_isalnum(*s) && *s != '-' && *s != '_') return FALSE; return TRUE; }
gboolean is_video(const char *s)  { return s && strlen(s) == 11 && tekens(s); }
gboolean is_kanaal(const char *s) { return s && strlen(s) == 24 && g_str_has_prefix(s, "UC") && tekens(s); }
gboolean is_lijst(const char *s)  { return s && strlen(s) >= 13 && strlen(s) < 80 && tekens(s); }

Item *item_nieuw(Soort s, const char *id) { Item *i = g_atomic_rc_box_new0(Item); i->soort = s; i->id = g_strdup(id); return i; }
static void item_leeg(gpointer p)
{
    Item *i = p; g_free(i->id); g_free(i->titel); g_free(i->kanaal); g_free(i->kanaalid); g_free(i->regel); g_free(i->duur); g_free(i->plaat);
    g_clear_object(&i->beeld); g_clear_pointer(&i->kaart, cairo_surface_destroy);
}
void item_weg(Item *i) { if (i) g_atomic_rc_box_release_full(i, item_leeg); }
static void reactie_weg(gpointer p) { Reactie *r = p; g_free(r->id); g_free(r->naam); g_free(r->tijd); g_free(r->tekst); g_free(r->duimen); g_free(r->token); g_free(r->meer); g_ptr_array_unref(r->onder); g_free(r); }
Lading *lading_nieuw(void) { Lading *l = g_new0(Lading, 1); l->reacties = g_ptr_array_new_with_free_func(reactie_weg); l->items = g_ptr_array_new_with_free_func((GDestroyNotify)item_weg); return l; }
void lading_weg(Lading *l)
{
    if (!l) return;
    g_ptr_array_unref(l->reacties); g_free(l->reactietoken); g_free(l->aantal); g_ptr_array_unref(l->items); g_free(l->token); g_free(l->naam); g_free(l->kanaal); g_free(l->kanaalid); g_free(l->datum); g_free(l->gezien); g_free(l->tekst); g_free(l->volgers); g_free(l);
}

char *geleden(gint64 toen)
{
    static const struct { gint64 s; const char *een, *meer, *one, *many; } M[] = {
        { 31557600, "jaar", "jaar", "year", "years" }, { 2629800, "maand", "maanden", "month", "months" }, { 604800, "week", "weken", "week", "weeks" },
        { 86400, "dag", "dagen", "day", "days" }, { 3600, "uur", "uur", "hour", "hours" }, { 60, "minuut", "minuten", "minute", "minutes" } };
    gint64 d = g_get_real_time() / G_USEC_PER_SEC - toen;
    for (guint i = 0; i < G_N_ELEMENTS(M); i++) if (d >= M[i].s) {
        gint64 n = d / M[i].s;
        return g_strdup_printf(T("%d %s geleden", "%d %s ago"), (int)n, n == 1 ? T(M[i].een, M[i].one) : T(M[i].meer, M[i].many));
    }
    return g_strdup(T("zojuist", "just now"));
}

/* ---- small helpers for JSON; every one of them takes NULL and unexpected kinds ---- */
static JsonObject *obj(JsonNode *n) { return n && JSON_NODE_HOLDS_OBJECT(n) ? json_node_get_object(n) : NULL; }
static JsonNode *lid(JsonNode *n, const char *naam) { JsonObject *o = obj(n); return o ? json_object_get_member(o, naam) : NULL; }
static JsonNode *pad(JsonNode *n, const char *p)   /* pad(n, "a/b/c") */
{
    char **d = g_strsplit(p, "/", -1); for (int i = 0; d[i] && n; i++) n = lid(n, d[i]);
    g_strfreev(d); return n;
}
static const char *str(JsonNode *n) { return n && JSON_NODE_HOLDS_VALUE(n) && json_node_get_value_type(n) == G_TYPE_STRING ? json_node_get_string(n) : NULL; }
static const char *lidstr(JsonNode *n, const char *naam) { return str(lid(n, naam)); }

/* the first string with this name, however deep, that passes the test */
static const char *diep(JsonNode *n, const char *naam, gboolean (*goed)(const char *))
{
    if (!n) return NULL;
    if (JSON_NODE_HOLDS_ARRAY(n)) {
        JsonArray *a = json_node_get_array(n);
        for (guint i = 0; i < json_array_get_length(a); i++) { const char *s = diep(json_array_get_element(a, i), naam, goed); if (s) return s; }
    } else if (obj(n)) {
        const char *s = lidstr(n, naam), *k; JsonNode *v; JsonObjectIter it; if (s && (!goed || goed(s))) return s;
        json_object_iter_init_ordered(&it, obj(n)); while (json_object_iter_next_ordered(&it, &k, &v)) if ((s = diep(v, naam, goed))) return s;
    }
    return NULL;
}
/* the three ways in which YouTube writes a text */
static char *tekst(JsonNode *n)
{
    const char *s = lidstr(n, "simpleText"); if (!s) s = lidstr(n, "content"); if (s) return g_strdup(s);
    JsonNode *r = lid(n, "runs"); if (!r || !JSON_NODE_HOLDS_ARRAY(r)) return NULL;
    GString *g = g_string_new(NULL); JsonArray *a = json_node_get_array(r);
    for (guint i = 0; i < json_array_get_length(a); i++) { s = lidstr(json_array_get_element(a, i), "text"); if (s) g_string_append(g, s); }
    return g_string_free(g, FALSE);
}
static char *samen(char *a, char *b)   /* "a, b", takes both */
{
    if (!a || !*a) { g_free(a); return b; } if (!b || !*b) { g_free(b); return a; }
    char *r = g_strconcat(a, ", ", b, NULL); g_free(a); g_free(b); return r;
}
/* pictures only from YouTube's own picture servers */
static gboolean plaatadres(const char *u)
{
    if (g_str_has_prefix(u, "//")) u += 2; else if (g_str_has_prefix(u, "https://")) u += 8; else return FALSE;
    size_t n = strcspn(u, "/?#"); char *h = g_strndup(u, n);
    gboolean ja = !strpbrk(h, "@:") && (g_str_has_suffix(h, ".ytimg.com") || g_str_has_suffix(h, ".ggpht.com") || g_str_has_suffix(h, ".googleusercontent.com"));
    g_free(h); return ja;
}
static char *plaat(JsonNode *n) { const char *u = diep(n, "url", plaatadres); return u ? g_strconcat(*u == '/' ? "https:" : "", u, NULL) : NULL; }

/* ---- the parts ---- */
static void video_oud(JsonNode *n, Lading *l)
{
    const char *id = lidstr(n, "videoId"); if (!is_video(id)) return;
    Item *i = item_nieuw(VIDEO, id); JsonNode *k = lid(n, "ownerText"); if (!k) k = lid(n, "shortBylineText"); if (!k) k = lid(n, "longBylineText");
    i->titel = tekst(lid(n, "title")); i->kanaal = tekst(k); i->kanaalid = g_strdup(diep(k, "browseId", is_kanaal)); i->duur = tekst(lid(n, "lengthText"));
    JsonNode *g = lid(n, "shortViewCountText"); i->regel = samen(tekst(g ? g : lid(n, "viewCountText")), tekst(lid(n, "publishedTimeText")));
    if (!*(i->regel ? i->regel : "")) { g_free(i->regel); i->regel = tekst(lid(n, "videoInfo")); }
    const char *st = diep(lid(n, "thumbnailOverlays"), "style", NULL), *b = diep(lid(n, "badges"), "style", NULL);
    i->live = (st && !strcmp(st, "LIVE")) || (b && strstr(b, "LIVE_NOW"));
    g_ptr_array_add(l->items, i);
}
static void lockup(JsonNode *n, Lading *l)
{
    const char *id = lidstr(n, "contentId"), *s = lidstr(n, "contentType"); if (!id || !s) return;
    gboolean film = !strcmp(s, "LOCKUP_CONTENT_TYPE_VIDEO"), lijst = !strcmp(s, "LOCKUP_CONTENT_TYPE_PLAYLIST") || !strcmp(s, "LOCKUP_CONTENT_TYPE_ALBUM") || !strcmp(s, "LOCKUP_CONTENT_TYPE_PODCAST");
    if (film ? !is_video(id) : !lijst || !is_lijst(id)) return;
    Item *i = item_nieuw(film ? VIDEO : LIJST, id); JsonNode *m = pad(n, "metadata/lockupMetadataViewModel"), *r = pad(m, "metadata/contentMetadataViewModel/metadataRows"), *o = lid(n, "contentImage");
    i->titel = tekst(lid(m, "title")); i->kanaalid = g_strdup(diep(m, "browseId", is_kanaal));
    const char *b = diep(o, "text", NULL), *bs = diep(o, "badgeStyle", NULL);
    if (film) { i->live = bs && strstr(bs, "LIVE"); if (!i->live && b && strchr(b, ':')) i->duur = g_strdup(b); }
    else { i->duur = g_strdup(b); i->plaat = plaat(o); }
    if (r && JSON_NODE_HOLDS_ARRAY(r)) {
        JsonArray *a = json_node_get_array(r); guint rijen = json_array_get_length(a);
        for (guint j = 0; j < rijen; j++) {
            JsonNode *p = lid(json_array_get_element(a, j), "metadataParts"); if (!p || !JSON_NODE_HOLDS_ARRAY(p)) continue;
            JsonArray *q = json_node_get_array(p); gboolean naam = j == 0 && (rijen > 1 || (i->kanaalid && json_array_get_length(q) > 1));   /* two lines, or a link to a channel: the first text is its name */
            for (guint k = 0; k < json_array_get_length(q); k++) {
                JsonNode *e = json_array_get_element(q, k); const char *voluit = lid(e, "leadingIcon") ? lidstr(e, "accessibilityLabel") : NULL;   /* a number beside a picture: the text for a screen reader says what it counts */
                char *t = tekst(lid(e, "text")); if (voluit && t && strrchr(voluit, ' ')) { char *x = g_strconcat(t, strrchr(voluit, ' '), NULL); g_free(t); t = x; }   /* "37K" and "37 thousand views": 37K views */
                if (naam && !i->kanaal) i->kanaal = t; else if (film) i->regel = samen(i->regel, t); else g_free(t);
            }
        }
    }
    if (!film) i->regel = g_strdup(T("Afspeellijst", "Playlist"));
    g_ptr_array_add(l->items, i);
}
static void kanaal(JsonNode *n, Lading *l)
{
    const char *id = lidstr(n, "channelId"); if (!is_kanaal(id)) return;
    Item *i = item_nieuw(KANAAL, id); i->titel = tekst(lid(n, "title")); i->kanaal = g_strdup(T("Kanaal", "Channel")); i->kanaalid = g_strdup(id); i->plaat = plaat(lid(n, "thumbnail"));
    char *v = tekst(lid(n, "videoCountText")), *s = tekst(lid(n, "subscriberCountText"));   /* since handles exist the number of followers is in the first one */
    if (s && *s == '@') { g_free(s); s = NULL; }
    i->regel = v && *v ? (g_free(s), v) : (g_free(v), s); g_ptr_array_add(l->items, i);
}

static const char *const OVER[] = { "reelShelfRenderer", "gridShelfViewModel", "shortsLockupViewModel", "engagementPanels", "playerOverlays", "adSlotRenderer", "topbar", "header", "frameworkUpdates", "trackingParams", "responseContext", NULL };
static void loop(JsonNode *n, Lading *l)
{
    if (JSON_NODE_HOLDS_ARRAY(n)) {
        JsonArray *a = json_node_get_array(n); guint voor = l->items->len, len = json_array_get_length(a); JsonNode *meer = NULL;
        for (guint i = 0; i < len; i++) {
            JsonNode *e = json_array_get_element(a, i), *c = lid(e, "continuationItemRenderer");
            if (c) meer = c; else loop(e, l);
        }
        if (meer && l->items->len > voor) {   /* "more" that belongs to films, not to the comments */
            const char *t = diep(lid(meer, "continuationEndpoint"), "token", NULL); if (!t) t = diep(meer, "token", NULL);
            if (t) { g_free(l->token); l->token = g_strdup(t); }
        }
        return;
    }
    if (!obj(n)) return;
    JsonObjectIter it; const char *k; JsonNode *v; json_object_iter_init_ordered(&it, obj(n));
    while (json_object_iter_next_ordered(&it, &k, &v)) {
        if (g_strv_contains(OVER, k)) continue;
        if (!strcmp(k, "videoRenderer") || !strcmp(k, "compactVideoRenderer") || !strcmp(k, "gridVideoRenderer") || !strcmp(k, "playlistVideoRenderer")) video_oud(v, l);
        else if (!strcmp(k, "lockupViewModel")) lockup(v, l);
        else if (!strcmp(k, "channelRenderer")) kanaal(v, l);
        else if (!strcmp(k, "itemSectionRenderer") && !g_strcmp0(lidstr(v, "sectionIdentifier"), "comment-item-section")) { g_free(l->reactietoken); l->reactietoken = g_strdup(diep(lid(v, "contents"), "token", NULL)); }
        else if (!strcmp(k, "videoPrimaryInfoRenderer")) {
            g_free(l->naam); l->naam = tekst(lid(v, "title")); g_free(l->datum); l->datum = tekst(lid(v, "dateText"));
            g_free(l->gezien); l->gezien = tekst(pad(v, "viewCount/videoViewCountRenderer/viewCount"));
        } else if (!strcmp(k, "videoSecondaryInfoRenderer")) {
            JsonNode *o = pad(v, "owner/videoOwnerRenderer"); g_free(l->tekst); l->tekst = tekst(lid(v, "attributedDescription")); if (!l->tekst) l->tekst = tekst(lid(v, "description"));
            g_free(l->kanaal); l->kanaal = tekst(lid(o, "title")); g_free(l->kanaalid); l->kanaalid = g_strdup(diep(lid(o, "title"), "browseId", is_kanaal)); g_free(l->volgers); l->volgers = tekst(lid(o, "subscriberCountText"));
        } else if (!strcmp(k, "channelMetadataRenderer")) {
            if (lidstr(v, "title")) { g_free(l->naam); l->naam = g_strdup(lidstr(v, "title")); }
            if (is_kanaal(lidstr(v, "externalId"))) { g_free(l->kanaalid); l->kanaalid = g_strdup(lidstr(v, "externalId")); }
        } else if (!strcmp(k, "playlistMetadataRenderer")) { if (lidstr(v, "title")) { g_free(l->naam); l->naam = g_strdup(lidstr(v, "title")); } }
        else loop(v, l);
    }
}
/* ---- comments: the order is in one part of the answer, what they say in another ---- */
static JsonArray *rijtje(JsonNode *n) { return n && JSON_NODE_HOLDS_ARRAY(n) ? json_node_get_array(n) : NULL; }
static void reactie(JsonNode *n, JsonNode *onder, GHashTable *h, Lading *l)
{
    const char *id = diep(n, "commentId", NULL), *s; JsonNode *p = id ? g_hash_table_lookup(h, id) : NULL, *e = lid(p, "properties"), *a = lid(p, "author"); char *t = tekst(lid(e, "content")); if (!t || !*g_strstrip(t)) { g_free(t); return; }
    Reactie *r = g_new0(Reactie, 1); r->onder = g_ptr_array_new_with_free_func(reactie_weg); r->id = g_strdup(id); r->tekst = t; r->naam = g_strdup(lidstr(a, "displayName")); r->tijd = g_strdup(lidstr(e, "publishedTime"));
    if ((s = lidstr(lid(p, "toolbar"), "likeCountNotliked"))) { r->duimen = g_strstrip(g_strdup(s)); if (!*r->duimen || !strcmp(r->duimen, "0")) g_clear_pointer(&r->duimen, g_free); }
    JsonNode *m = lid(a, "isCreator"); r->maker = m && JSON_NODE_HOLDS_VALUE(m) && json_node_get_boolean(m); r->vast = diep(n, "pinnedText", NULL) != NULL;
    r->token = g_strdup(diep(onder, "token", NULL)); if (r->token) r->meer = tekst(pad(onder, "commentRepliesRenderer/viewReplies/buttonRenderer/text")); g_ptr_array_add(l->reacties, r);
}
static void reacties(JsonNode *n, Lading *l)
{
    JsonArray *m = rijtje(pad(n, "frameworkUpdates/entityBatchUpdate/mutations")), *a = rijtje(lid(n, "onResponseReceivedEndpoints")), *c; if (!a) return;
    GHashTable *h = g_hash_table_new(g_str_hash, g_str_equal);
    for (guint i = 0; m && i < json_array_get_length(m); i++) { JsonNode *p = pad(json_array_get_element(m, i), "payload/commentEntityPayload"); const char *id = lidstr(lid(p, "properties"), "commentId"); if (id) g_hash_table_insert(h, (char *)id, p); }
    for (guint i = 0; i < json_array_get_length(a); i++) {
        JsonNode *e = json_array_get_element(a, i), *d = lid(e, "reloadContinuationItemsCommand"); if (!d) d = lid(e, "appendContinuationItemsAction");
        if (!(c = rijtje(lid(d, "continuationItems")))) continue;
        for (guint k = 0; k < json_array_get_length(c); k++) {
            JsonNode *x = json_array_get_element(c, k), *v;
            if ((v = lid(x, "commentsHeaderRenderer"))) { g_free(l->aantal); l->aantal = tekst(lid(v, "countText")); }
            else if ((v = lid(x, "commentThreadRenderer"))) reactie(lid(v, "commentViewModel"), lid(v, "replies"), h, l);
            else if ((v = lid(x, "commentViewModel"))) reactie(v, NULL, h, l);
            else if ((v = lid(x, "continuationItemRenderer"))) { g_free(l->reactietoken); l->reactietoken = g_strdup(diep(v, "token", NULL)); }
        }
    }
    g_hash_table_unref(h);
}
Lading *ontleed(const char *data, gssize len, GError **fout)
{
    JsonParser *p = json_parser_new_immutable(); Lading *l = NULL;
    if (json_parser_load_from_data(p, data, len, fout)) { l = lading_nieuw(); JsonNode *r = json_parser_get_root(p); if (r) { loop(r, l); reacties(r, l); } }
    g_object_unref(p); return l;
}

/* ---- RSS ---- */
typedef struct { Lading *l; Item *i; GString *t; char *auteur, *kid; gboolean kort; } Rss;
static void r_begin(GMarkupParseContext *c, const char *e, const char **an, const char **av, gpointer d, GError **f)
{
    Rss *r = d; g_string_truncate(r->t, 0); if (!strcmp(e, "entry")) { item_weg(r->i); r->i = item_nieuw(VIDEO, NULL); r->kort = FALSE; }
    if (!r->i) return;
    for (int k = 0; an[k]; k++) {
        if (!strcmp(e, "link") && !strcmp(an[k], "href") && strstr(av[k], "/shorts/")) r->kort = TRUE;
        if (!strcmp(e, "media:statistics") && !strcmp(an[k], "views")) { gint64 v = g_ascii_strtoll(av[k], NULL, 10); g_free(r->i->regel);
            r->i->regel = v >= 1000000 ? g_strdup_printf(T("%.1f mln. weergaven", "%.1fM views"), v / 1e6) : v >= 10000 ? g_strdup_printf(T("%dK weergaven", "%dK views"), (int)(v / 1000)) : g_strdup_printf(T("%d weergaven", "%d views"), (int)v); }
    }
}
static void r_tekst(GMarkupParseContext *c, const char *s, gsize n, gpointer d, GError **f) { g_string_append_len(((Rss *)d)->t, s, n); }
static void r_eind(GMarkupParseContext *c, const char *e, gpointer d, GError **f)
{
    Rss *r = d; const char *t = r->t->str; Item *i = r->i;
    if (!strcmp(e, "name") && !r->auteur) r->auteur = g_strdup(t);
    if (!i) { if (!strcmp(e, "yt:channelId") && !r->kid) r->kid = g_str_has_prefix(t, "UC") ? g_strdup(t) : g_strconcat("UC", t, NULL); return; }   /* the head of the file leaves out "UC" */
    if (!strcmp(e, "yt:videoId")) { g_free(i->id); i->id = g_strdup(t); }
    else if (!strcmp(e, "title") && !i->titel) i->titel = g_strdup(t);
    else if (!strcmp(e, "published")) { GDateTime *w = g_date_time_new_from_iso8601(t, NULL); if (w) { i->datum = g_date_time_to_unix(w); g_date_time_unref(w); } }
    else if (!strcmp(e, "entry")) {
        r->i = NULL; if (r->kort || !is_video(i->id)) { item_weg(i); return; }
        i->kanaal = g_strdup(r->auteur); i->kanaalid = is_kanaal(r->kid) ? g_strdup(r->kid) : NULL; i->regel = samen(i->regel, geleden(i->datum)); g_ptr_array_add(r->l->items, i);
    }
}
Lading *ontleed_rss(const char *data, gssize len, GError **fout)
{
    static const GMarkupParser P = { r_begin, r_eind, r_tekst, NULL, NULL };
    Rss r = { lading_nieuw(), NULL, g_string_new(NULL), NULL, NULL, FALSE }; GMarkupParseContext *c = g_markup_parse_context_new(&P, G_MARKUP_TREAT_CDATA_AS_TEXT, &r, NULL);
    gboolean goed = g_markup_parse_context_parse(c, data, len, fout) && g_markup_parse_context_end_parse(c, fout);
    if (goed) { r.l->naam = g_strdup(r.auteur); r.l->kanaalid = is_kanaal(r.kid) ? g_strdup(r.kid) : NULL; } else { lading_weg(r.l); r.l = NULL; }
    g_markup_parse_context_free(c); item_weg(r.i); g_string_free(r.t, TRUE); g_free(r.auteur); g_free(r.kid); return r.l;
}
