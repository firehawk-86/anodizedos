/* proef.c: ontleed.c by itself: proef json|rss FILE... prints what it found; "kapot" also feeds it damaged versions */
#include "ontleed.h"
#include <string.h>
#include <stdlib.h>
static void reacties(GPtrArray *a) { for (guint i = 0; i < a->len; i++) { Reactie *r = a->pdata[i]; g_print("  # %s%s%s | %s | %s | %s | answers: %s %s\n", r->naam, r->maker ? " (maker)" : "", r->vast ? " (pinned)" : "", r->tijd, r->duimen, r->tekst, r->token ? "yes" : "no", r->meer); } }
static void toon(Lading *l) { g_print("comments: %u (%s), more: %s\n", l->reacties->len, l->aantal, l->reactietoken ? "yes" : "no"); reacties(l->reacties); g_print("%u items, more: %s, name: %s, channel: %s, date: %s, seen: %s, followers: %s, text: %.40s\n", l->items->len, l->token ? "yes" : "no", l->naam, l->kanaalid, l->datum, l->gezien, l->volgers, l->tekst ? l->tekst : "-");
    for (guint i = 0; i < l->items->len; i++) { Item *x = l->items->pdata[i]; g_print("  %d %s | %s | %s (%s) | %s | %s%s | %.60s\n", x->soort, x->id, x->titel, x->kanaal, x->kanaalid, x->regel, x->duur, x->live ? " LIVE" : "", x->plaat ? x->plaat : ""); } }
int main(int n, char **a)
{
    nl = !g_strcmp0(g_getenv("TAAL"), "nl"); if (n < 3) return 2; Lading *(*f)(const char *, gssize, GError **) = !strcmp(a[1], "rss") ? ontleed_rss : ontleed;
    for (int k = 2; k < n; k++) {
        char *d; gsize len; GError *e = NULL; if (!g_file_get_contents(a[k], &d, &len, &e)) { g_print("%s\n", e->message); return 1; }
        if (strcmp(a[1], "kapot")) { Lading *l = f(d, len, &e); if (l) toon(l); else g_print("fault: %s\n", e->message); lading_weg(l); g_clear_error(&e); }
        else for (int r = 0; r < 400; r++) { char *m = g_memdup2(d, len); int s = 1 + rand() % 30; while (s--) { gsize p = rand() % len; switch (rand() % 3) { case 0: m[p] = rand(); break; case 1: m[p] = "{}[],:\"0n"[rand() % 9]; break; default: { gsize q = rand() % len, w = rand() % 200; if (p + w < len && q + w < len) memmove(m + p, m + q, w); } } }
            Lading *l = (r & 1 ? ontleed : ontleed_rss)(m, r % 7 ? len : rand() % len, NULL); lading_weg(l); g_free(m); }
        g_free(d);
    }
    return 0;
}
