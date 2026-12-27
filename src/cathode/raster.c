/* raster.c: draws the films itself instead of a handful of widgets for each. Every film is drawn once into a picture on
 * the graphics card; scrolling and pointing only copy those. What is far out of sight is thrown away again. */
#include "raster.h"
#include <math.h>

struct Raster { gboolean lijst, bezig; const RasterDoen *doen; GtkWidget *sw, *da; GtkAdjustment *adj; GPtrArray *items; int kol, kw, kh, tw, th, wijs, gekozen, ingedrukt; gboolean opkanaal, toets; double boven; guint ruim; };
#define RAND (r->lijst ? 12 : 22)      /* room around everything */
#define TUSSEN (r->lijst ? 0 : 18)     /* between columns */
#define ONDER (r->lijst ? 12 : 22)     /* between rows */
#define LEEG 12                        /* number of grey places while waiting */

static int aantal(Raster *r) { return r->items && r->items->len ? (int)r->items->len : r->bezig ? LEEG : 0; }
static void maten(Raster *r)
{
    int b = gtk_widget_get_allocated_width(r->da) - 2 * RAND; if (b < 120) b = 120;
    if (r->lijst) { r->kol = 1; r->kw = b; r->tw = 150; r->th = 84; r->kh = 84; }
    else { r->kol = MAX(1, (b + TUSSEN) / (236 + TUSSEN)); r->kw = (b - (r->kol - 1) * TUSSEN) / r->kol; r->tw = r->kw; r->th = r->kw * 9 / 16; r->kh = r->th + 82; }
    int rijen = (aantal(r) + r->kol - 1) / r->kol; gtk_widget_set_size_request(r->da, -1, rijen ? 2 * RAND + rijen * r->kh + (rijen - 1) * ONDER : 1);
}
static GdkRectangle plaats(Raster *r, int n) { GdkRectangle p = { RAND + n % r->kol * (r->kw + TUSSEN), RAND + n / r->kol * (r->kh + ONDER), r->kw, r->kh }; return p; }
static void teken(Raster *r, int n) { if (n < 0 || !r->kol) return; GdkRectangle p = plaats(r, n); gtk_widget_queue_draw_area(r->da, p.x - 10, p.y - 10, p.width + 20, p.height + 20); }
static int onder(Raster *r, double x, double y)
{
    if (!r->items) return -1;
    for (int k = 0; k < r->kol; k++) { int n = (int)((y - RAND) / (r->kh + ONDER)) * r->kol + k; if (n < 0 || n >= (int)r->items->len) continue; GdkRectangle p = plaats(r, n); if (x >= p.x - 4 && x < p.x + p.width + 4 && y >= p.y - 4 && y < p.y + p.height + 6) return n; }
    return -1;
}
static void rond(cairo_t *c, double x, double y, double b, double h, double s)
{
    cairo_new_sub_path(c); cairo_arc(c, x + b - s, y + s, s, -G_PI_2, 0); cairo_arc(c, x + b - s, y + h - s, s, 0, G_PI_2); cairo_arc(c, x + s, y + h - s, s, G_PI_2, G_PI); cairo_arc(c, x + s, y + s, s, G_PI, 1.5 * G_PI); cairo_close_path(c);
}
static void inkt(cairo_t *c, GdkRGBA *k, double a) { cairo_set_source_rgba(c, k->red, k->green, k->blue, a); }
static int regel(Raster *r, cairo_t *c, const char *s, int x, int y, int b, int regels, double maat, PangoWeight w)
{
    if (!s || !*s) return 0;
    PangoLayout *l = gtk_widget_create_pango_layout(r->da, NULL); PangoFontDescription *f = pango_font_description_copy(pango_context_get_font_description(gtk_widget_get_pango_context(r->da)));
    pango_font_description_set_absolute_size(f, maat * PANGO_SCALE); pango_font_description_set_weight(f, w); pango_layout_set_font_description(l, f);
    char *een = g_strdelimit(g_strdup(s), "\n\r\t", ' '); pango_layout_set_text(l, een, -1); g_free(een);
    pango_layout_set_width(l, b * PANGO_SCALE); pango_layout_set_height(l, -regels); pango_layout_set_ellipsize(l, PANGO_ELLIPSIZE_END); pango_layout_set_wrap(l, PANGO_WRAP_WORD_CHAR); pango_layout_set_auto_dir(l, FALSE);
    int h; pango_layout_get_pixel_size(l, NULL, &h); cairo_move_to(c, x, y); pango_cairo_show_layout(c, l); pango_font_description_free(f); g_object_unref(l); return h;
}
/* the small dark label on a picture: the length, or that it is live */
static void label(Raster *r, cairo_t *c, const char *s, int rechts, int ondr, gboolean live)
{
    PangoLayout *l = gtk_widget_create_pango_layout(r->da, s); PangoFontDescription *f = pango_font_description_copy(pango_context_get_font_description(gtk_widget_get_pango_context(r->da))); int b, h;
    pango_font_description_set_absolute_size(f, 11 * PANGO_SCALE); pango_font_description_set_weight(f, PANGO_WEIGHT_MEDIUM); pango_layout_set_font_description(l, f); pango_layout_get_pixel_size(l, &b, &h);
    rond(c, rechts - b - 16, ondr - h - 8, b + 10, h + 2, 3); if (live) cairo_set_source_rgb(c, .812, .204, .251); else cairo_set_source_rgba(c, 0, 0, 0, .78); cairo_fill(c);
    cairo_set_source_rgb(c, 1, 1, 1); cairo_move_to(c, rechts - b - 11, ondr - h - 7); pango_cairo_show_layout(c, l); pango_font_description_free(f); g_object_unref(l);
}
static void maak(Raster *r, Item *i, GdkRGBA *fg, GdkRGBA *acc)
{
    g_clear_pointer(&i->kaart, cairo_surface_destroy); i->kaart = gdk_window_create_similar_surface(gtk_widget_get_window(r->da), CAIRO_CONTENT_COLOR_ALPHA, r->kw, r->kh); i->kaartbreed = r->kw;
    cairo_t *c = cairo_create(i->kaart); gboolean rondje = i->soort == KANAAL; double m = MIN(r->tw, r->th) - (r->lijst ? 6 : 24);
    cairo_save(c); if (rondje) cairo_arc(c, r->tw / 2., r->th / 2., m / 2, 0, 2 * G_PI); else rond(c, 0, 0, r->tw, r->th, 6); cairo_clip(c); inkt(c, fg, .08); cairo_paint(c);
    if (i->beeld) {
        double pb = gdk_pixbuf_get_width(i->beeld), ph = gdk_pixbuf_get_height(i->beeld), b = rondje ? m : r->tw, h = rondje ? m : r->th, s = MAX(b / pb, h / ph);   /* fill the place, cut off what sticks out */
        GdkPixbuf *p = gdk_pixbuf_scale_simple(i->beeld, MAX(1, (int)ceil(pb * s)), MAX(1, (int)ceil(ph * s)), GDK_INTERP_BILINEAR);
        if (p) { gdk_cairo_set_source_pixbuf(c, p, (r->tw - gdk_pixbuf_get_width(p)) / 2, (r->th - gdk_pixbuf_get_height(p)) / 2); cairo_paint(c); g_object_unref(p); }
    }
    if (i->totaal > 0 && i->pos > 0) { cairo_set_source_rgba(c, 0, 0, 0, .55); cairo_rectangle(c, 0, r->th - 4, r->tw, 4); cairo_fill(c); inkt(c, acc, 1); cairo_rectangle(c, 0, r->th - 4, r->tw * MIN(1, i->pos / i->totaal), 4); cairo_fill(c); }
    cairo_restore(c);
    if (i->live) label(r, c, T("Live", "Live"), r->tw, r->th, TRUE); else if (i->duur && *i->duur) label(r, c, i->duur, r->tw, r->th, FALSE);
    int x = r->lijst ? r->tw + 12 : 0, y = r->lijst ? -1 : r->th + 8, b = r->kw - x;
    inkt(c, fg, 1); y += regel(r, c, i->titel, x, y, b, 2, 13, PANGO_WEIGHT_SEMIBOLD) + 4;
    inkt(c, fg, .66); y += regel(r, c, i->kanaal, x, y, b, 1, 12, PANGO_WEIGHT_NORMAL) + 1; regel(r, c, i->regel, x, y, b, 1, 12, PANGO_WEIGHT_NORMAL);
    cairo_destroy(c);
}
static void kleuren(Raster *r, GdkRGBA *fg, GdkRGBA *acc)
{
    GtkStyleContext *s = gtk_widget_get_style_context(r->da); gtk_style_context_get_color(s, gtk_style_context_get_state(s), fg);
    if (!gtk_style_context_lookup_color(s, "theme_selected_bg_color", acc)) gdk_rgba_parse(acc, "#2B68B0");
}
static gboolean op_teken(GtkWidget *w, cairo_t *c, Raster *r)
{
    GdkRectangle k; GdkRGBA fg, acc; if (!gdk_cairo_get_clip_rectangle(c, &k) || !r->kol) return FALSE;
    kleuren(r, &fg, &acc); int n = MAX(0, (k.y - RAND) / (r->kh + ONDER)) * r->kol, eind = aantal(r);
    for (; n < eind; n++) {
        GdkRectangle p = plaats(r, n); if (p.y - 10 > k.y + k.height) break;
        if (!r->items || !r->items->len) { inkt(c, &fg, .07); rond(c, p.x, p.y, r->tw, r->th, 6); cairo_fill(c); int x = r->lijst ? p.x + r->tw + 12 : p.x, y = r->lijst ? p.y + 4 : p.y + r->th + 12, b = r->lijst ? r->kw - r->tw - 12 : r->kw; cairo_rectangle(c, x, y, b * .85, 9); cairo_rectangle(c, x, y + 18, b * .5, 9); cairo_fill(c); continue; }
        Item *i = r->items->pdata[n]; if (!i->kaart || i->kaartbreed != r->kw) maak(r, i, &fg, &acc);
        if (!i->beeldstaat) { i->beeldstaat = 1; r->doen->haal(r, i); }
        if (n == r->wijs) { inkt(c, &fg, .07); rond(c, p.x - 8, p.y - 8, p.width + 16, p.height + (r->lijst ? 16 : 12), 9); cairo_fill(c); }
        cairo_set_source_surface(c, i->kaart, p.x, p.y); cairo_paint(c);
        if (n == r->gekozen && r->toets && gtk_widget_has_focus(w)) { inkt(c, &acc, 1); cairo_set_line_width(c, 2); rond(c, p.x - 7, p.y - 7, p.width + 14, p.height + (r->lijst ? 14 : 10), 8); cairo_stroke(c); }
    }
    return FALSE;
}
/* what is more than two screens away gives its memory back; the picture itself is still in the store on disk */
static gboolean opruimen(gpointer d)
{
    Raster *r = d; r->ruim = 0; if (!r->items || !r->kol) return G_SOURCE_REMOVE;
    double v = gtk_adjustment_get_value(r->adj), h = gtk_adjustment_get_page_size(r->adj);
    for (guint n = 0; n < r->items->len; n++) { Item *i = r->items->pdata[n]; GdkRectangle p = plaats(r, n); if (p.y + p.height > v - 2 * h && p.y < v + 3 * h) continue; g_clear_pointer(&i->kaart, cairo_surface_destroy); g_clear_object(&i->beeld); if (i->beeldstaat == 2) i->beeldstaat = 0; }
    return G_SOURCE_REMOVE;
}
static void op_schuif(GtkAdjustment *a, Raster *r)
{
    if (r->items && r->items->len && !r->bezig && gtk_adjustment_get_value(a) + 2 * gtk_adjustment_get_page_size(a) > gtk_adjustment_get_upper(a) && r->doen->meer) r->doen->meer();
    if (!r->ruim) r->ruim = g_timeout_add(700, opruimen, r);
}
static void op_maat(GtkWidget *w, GdkRectangle *a, Raster *r) { int k = r->kol, b = r->kw; maten(r); if (k != r->kol || b != r->kw) gtk_widget_queue_draw(w); }
static void op_bereik(GtkAdjustment *a, Raster *r) { if (r->boven >= 0 && gtk_adjustment_get_upper(a) - gtk_adjustment_get_page_size(a) >= r->boven) { double b = r->boven; r->boven = -1; gtk_adjustment_set_value(a, b); } op_schuif(a, r); }
static void op_stijl(GtkWidget *w, Raster *r) { if (r->items) for (guint n = 0; n < r->items->len; n++) g_clear_pointer(&((Item *)r->items->pdata[n])->kaart, cairo_surface_destroy); gtk_widget_queue_draw(w); }
static void wijs(Raster *r, int n) { if (n == r->wijs) return; teken(r, r->wijs); r->wijs = n; teken(r, n); GdkWindow *g = gtk_widget_get_window(r->da); if (g) { GdkCursor *c = n >= 0 ? gdk_cursor_new_from_name(gdk_window_get_display(g), "pointer") : NULL; gdk_window_set_cursor(g, c); if (c) g_object_unref(c); } }
static gboolean op_beweeg(GtkWidget *w, GdkEventMotion *e, Raster *r) { wijs(r, onder(r, e->x, e->y)); return FALSE; }
static gboolean op_weg(GtkWidget *w, GdkEventCrossing *e, Raster *r) { wijs(r, -1); return FALSE; }
static gboolean op_druk(GtkWidget *w, GdkEventButton *e, Raster *r)
{
    int n = onder(r, e->x, e->y); if (e->type != GDK_BUTTON_PRESS || n < 0) return FALSE;
    r->toets = FALSE; r->gekozen = n; gtk_widget_grab_focus(w); if (gdk_event_triggers_context_menu((GdkEvent *)e)) { r->doen->menu(r->items->pdata[n], n, (GdkEvent *)e); return TRUE; }
    r->ingedrukt = e->button == 1 ? n : -1; return TRUE;
}
static gboolean op_los(GtkWidget *w, GdkEventButton *e, Raster *r)
{
    int n = onder(r, e->x, e->y), was = r->ingedrukt; r->ingedrukt = -1; if (e->button != 1 || n < 0 || n != was) return FALSE;
    Item *i = r->items->pdata[n]; GdkRectangle p = plaats(r, n); double y = e->y - p.y - (r->lijst ? 0 : r->th); PangoRectangle k; (void)k;
    /* the line with the name of the channel: below the title of one or two lines */
    int h = 0; if (i->titel) { cairo_surface_t *s = cairo_image_surface_create(CAIRO_FORMAT_A8, 1, 1); cairo_t *c = cairo_create(s); h = regel(r, c, i->titel, 0, 0, r->lijst ? r->kw - r->tw - 12 : r->kw, 2, 13, PANGO_WEIGHT_SEMIBOLD); cairo_destroy(c); cairo_surface_destroy(s); }
    int van = h + (r->lijst ? 2 : 11); if (i->soort == VIDEO && i->kanaalid && y >= van && y < van + 18 && (!r->lijst || e->x > p.x + r->tw)) r->doen->kanaal(i); else r->doen->open(i, n);
    return TRUE;
}
static void inbeeld(Raster *r, int n) { GdkRectangle p = plaats(r, n); gtk_adjustment_clamp_page(r->adj, p.y - RAND, p.y + p.height + RAND); }
static gboolean op_toets(GtkWidget *w, GdkEventKey *e, Raster *r)
{
    int n = r->gekozen, len = r->items ? (int)r->items->len : 0; if (!len || e->state & (GDK_CONTROL_MASK | GDK_MOD1_MASK)) return FALSE;
    switch (e->keyval) {
        case GDK_KEY_Left: n--; break; case GDK_KEY_Right: n++; break; case GDK_KEY_Up: n -= r->kol; break; case GDK_KEY_Down: n += r->kol; break; case GDK_KEY_Home: n = 0; break; case GDK_KEY_End: n = len - 1; break;
        case GDK_KEY_Return: case GDK_KEY_KP_Enter: if (n >= 0 && n < len) r->doen->open(r->items->pdata[n], n); return TRUE;
        case GDK_KEY_Menu: if (n >= 0 && n < len) r->doen->menu(r->items->pdata[n], n, (GdkEvent *)e); return TRUE;
        default: return FALSE; }
    if (r->gekozen < 0) n = 0; if (n < 0) { if (e->keyval == GDK_KEY_Up) return FALSE; n = 0; }
    teken(r, r->gekozen); r->toets = TRUE; r->gekozen = MIN(n, len - 1); teken(r, r->gekozen); inbeeld(r, r->gekozen); return TRUE;
}
static gboolean op_focus(GtkWidget *w, GdkEventFocus *e, Raster *r) { if (e->in && r->gekozen < 0 && r->items && r->items->len) { r->gekozen = 0; r->toets = TRUE; } teken(r, r->gekozen); return FALSE; }

Raster *raster_nieuw(gboolean lijst, const RasterDoen *doen)
{
    Raster *r = g_new0(Raster, 1); r->lijst = lijst; r->doen = doen; r->wijs = r->gekozen = r->ingedrukt = -1; r->boven = -1; r->da = gtk_drawing_area_new(); r->sw = gtk_scrolled_window_new(NULL, NULL);
    gtk_scrolled_window_set_policy(GTK_SCROLLED_WINDOW(r->sw), GTK_POLICY_NEVER, GTK_POLICY_AUTOMATIC); gtk_container_add(GTK_CONTAINER(r->sw), r->da); r->adj = gtk_scrolled_window_get_vadjustment(GTK_SCROLLED_WINDOW(r->sw));
    gtk_widget_set_can_focus(r->da, TRUE); gtk_widget_add_events(r->da, GDK_POINTER_MOTION_MASK | GDK_LEAVE_NOTIFY_MASK | GDK_BUTTON_PRESS_MASK | GDK_BUTTON_RELEASE_MASK | GDK_KEY_PRESS_MASK | GDK_FOCUS_CHANGE_MASK);
    atk_object_set_name(gtk_widget_get_accessible(r->da), T("Video's", "Videos"));
    g_signal_connect(r->da, "draw", G_CALLBACK(op_teken), r); g_signal_connect(r->da, "size-allocate", G_CALLBACK(op_maat), r); g_signal_connect(r->da, "style-updated", G_CALLBACK(op_stijl), r); g_signal_connect(r->da, "motion-notify-event", G_CALLBACK(op_beweeg), r); g_signal_connect(r->da, "leave-notify-event", G_CALLBACK(op_weg), r);
    g_signal_connect(r->da, "button-press-event", G_CALLBACK(op_druk), r); g_signal_connect(r->da, "button-release-event", G_CALLBACK(op_los), r); g_signal_connect(r->da, "key-press-event", G_CALLBACK(op_toets), r); g_signal_connect(r->da, "focus-in-event", G_CALLBACK(op_focus), r); g_signal_connect(r->da, "focus-out-event", G_CALLBACK(op_focus), r);
    g_signal_connect(r->adj, "value-changed", G_CALLBACK(op_schuif), r); g_signal_connect(r->adj, "changed", G_CALLBACK(op_bereik), r); return r;
}
GtkWidget *raster_widget(Raster *r) { return r->sw; }
double raster_boven(Raster *r) { return gtk_adjustment_get_value(r->adj); }
void raster_focus(Raster *r) { gtk_widget_grab_focus(r->da); }
void raster_ververs(Raster *r, gboolean bezig) { r->bezig = bezig; maten(r); gtk_widget_queue_draw(r->da); }
void raster_zet(Raster *r, GPtrArray *items, gboolean bezig, double boven)
{
    if (r->items != items) { if (r->items) { for (guint n = 0; n < r->items->len; n++) { Item *i = r->items->pdata[n]; g_clear_pointer(&i->kaart, cairo_surface_destroy); g_clear_object(&i->beeld); if (i->beeldstaat == 2) i->beeldstaat = 0; } g_ptr_array_unref(r->items); } r->items = items ? g_ptr_array_ref(items) : NULL; }
    r->wijs = r->gekozen = r->ingedrukt = -1; r->boven = boven > 0 ? boven : -1; gtk_adjustment_set_value(r->adj, 0); raster_ververs(r, bezig);
}
void raster_beeld(Raster *r, Item *i, GdkPixbuf *p)
{
    i->beeldstaat = p ? 2 : 3; g_clear_object(&i->beeld); if (p) i->beeld = g_object_ref(p); g_clear_pointer(&i->kaart, cairo_surface_destroy);
    if (r->items) for (guint n = 0; n < r->items->len; n++) if (r->items->pdata[n] == i) { teken(r, n); break; }
}
