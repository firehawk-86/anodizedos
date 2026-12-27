/* raster.h: the grid with films (or the narrow list beside a film) */
#ifndef RASTER_H
#define RASTER_H
#include <gtk/gtk.h>
#include "ontleed.h"
typedef struct Raster Raster;
typedef struct {
    void (*open)(Item *i, guint nr);
    void (*kanaal)(Item *i);
    void (*menu)(Item *i, guint nr, GdkEvent *e);
    void (*meer)(void);            /* the end is near: get the next part */
    void (*haal)(Raster *r, Item *i);   /* this picture is needed now; answer with raster_beeld */
} RasterDoen;
Raster *raster_nieuw(gboolean lijst, const RasterDoen *doen);
GtkWidget *raster_widget(Raster *r);
void raster_zet(Raster *r, GPtrArray *items, gboolean bezig, double boven);   /* other content */
void raster_ververs(Raster *r, gboolean bezig);                              /* same content, now longer */
void raster_beeld(Raster *r, Item *i, GdkPixbuf *p);                         /* p NULL: there is no picture */
double raster_boven(Raster *r);
void raster_focus(Raster *r);
#endif
