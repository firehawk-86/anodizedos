/* speler.h: mpv in a place of our window, and the helper that finds the film */
#ifndef SPELER_H
#define SPELER_H
#include <gtk/gtk.h>
typedef struct { char *taal, *naam, *url; gboolean machine; } Ondertitel;
typedef struct { int hoogte, snel; GArray *hoogtes; GPtrArray *ondertitels; gboolean live; } Keuzes;   /* what this film offers; hoogte 0: not known yet; snel: its 1080p has this many pictures a second, too many for a G5 */
typedef struct {
    void (*stap)(int stap);                       /* 1 found, 2 loaded, 3 there is a picture */
    void (*fout)(const char *soort, const char *tekst);
    void (*tijd)(double pos, double totaal);
    void (*pauze)(gboolean staat);
    void (*wacht)(gboolean ja);                   /* the connection does not keep up */
    void (*einde)(void);
    void (*geenondertitel)(void);                 /* YouTube did not give the one that was chosen */
} SpelerDoen;
void speler_begin(GtkWidget *plek, const SpelerDoen *doen);
void speler_warm(void);                           /* start the helper, so that the first film does not wait for it */
void speler_speel(const char *id, int hoogte, double vanaf, const char *titel);
void speler_stop(void);                           /* no film; mpv stays ready */
void speler_dicht(void);                          /* the program ends */
void speler_pauze(gboolean ja);
gboolean speler_staat(void);                      /* paused */
void speler_naar(double s);
void speler_volume(int v);
void speler_stil(gboolean ja);
void speler_beeld(gboolean ja);                   /* no picture: only the sound goes on, which costs the processor next to nothing */
void speler_ondertitel(const Ondertitel *o);      /* NULL: none */
const Keuzes *speler_keuzes(void);
void praat(const char *f, ...) G_GNUC_PRINTF(1, 2);   /* only with CATHODE_PRAAT=1: a line with the time in ms, for measuring */
#endif
