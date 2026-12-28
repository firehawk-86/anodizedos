/* ontleed.h: what YouTube answers, turned into a plain list of things to show */
#ifndef ONTLEED_H
#define ONTLEED_H
#include <gdk-pixbuf/gdk-pixbuf.h>
#include <cairo.h>

typedef enum { VIDEO, KANAAL, LIJST } Soort;
typedef struct {
    Soort soort; char *id, *titel, *kanaal, *kanaalid;   /* id: film, channel or playlist */
    char *regel, *duur, *plaat;                          /* views and age, length, address of the picture */
    gboolean live; gint64 datum; double pos, totaal;     /* where the owner stopped looking, seconds */
    GdkPixbuf *beeld; int beeldstaat; cairo_surface_t *kaart; int kaartbreed;   /* used by raster.c only */
} Item;
typedef struct Reactie { char *id, *naam, *tijd, *tekst, *duimen, *token, *meer; gboolean maker, vast, bezig; GPtrArray *onder; } Reactie;   /* token: asks for the answers below it, meer: YouTube's words for that ("185 replies") */
typedef struct {
    GPtrArray *reacties; char *reactietoken, *aantal;    /* comments; the token asks for the first or the next ones */
    GPtrArray *items; char *token;                       /* token: asks for the next part */
    char *naam, *kanaal, *kanaalid, *datum, *gezien, *tekst, *volgers;   /* about the film or the channel itself */
} Lading;

Item *item_nieuw(Soort s, const char *id);
#define item_ref(i) ((Item *)g_atomic_rc_box_acquire(i))
void item_weg(Item *i);
Lading *lading_nieuw(void);
void lading_weg(Lading *l);
Lading *ontleed(const char *data, gssize len, GError **fout);        /* answer of search, next or browse */
Lading *ontleed_rss(const char *data, gssize len, GError **fout);    /* newest films of one channel */
gboolean is_video(const char *s);
gboolean is_kanaal(const char *s);
gboolean is_lijst(const char *s);
char *geleden(gint64 toen);                              /* "3 days ago" */
extern gboolean nl;                                      /* Dutch, else English */
#define T(a, b) (nl ? (a) : (b))
#endif
