/* vterijen.c NAME STEPS: how much does the terminal draw again for one letter, and is what it leaves out really unchanged?
 * After each of STEPS random pieces of output (the same ones at every run) the window's picture is taken, then everything is drawn again and the two must be the same, dot for dot. */
#include <vte/vte.h>
#include <gdk/gdkx.h>
#include <stdlib.h>
#include <string.h>
static double vlak; static int keer; static gint64 laatst; static guint32 zaad = 20261228;
static guint r(guint n) { zaad = zaad * 1664525u + 1013904223u; return (zaad >> 8) % n; }
static gboolean teken(GtkWidget *w, cairo_t *c, gpointer d) { GdkRectangle k; cairo_rectangle_list_t *l = cairo_copy_clip_rectangle_list(c); if (l->status == CAIRO_STATUS_SUCCESS) for (int i = 0; i < l->num_rectangles; i++) vlak += l->rectangles[i].width * l->rectangles[i].height; else if (gdk_cairo_get_clip_rectangle(c, &k)) vlak += (double)k.width * k.height; cairo_rectangle_list_destroy(l); keer++; laatst = g_get_monotonic_time(); return FALSE; }
static void rust(void) { gint64 t = laatst = g_get_monotonic_time(); while (g_get_monotonic_time() - laatst < 120000 && g_get_monotonic_time() - t < 5000000) { while (gtk_events_pending()) gtk_main_iteration_do(FALSE); g_usleep(2000); } }
static GdkPixbuf *beeld(GtkWidget *v) { GdkWindow *w = gtk_widget_get_window(v); gdk_display_sync(gdk_display_get_default()); return gdk_pixbuf_get_from_window(w, 0, 0, gdk_window_get_width(w), gdk_window_get_height(w)); }
static int anders(GdkPixbuf *a, GdkPixbuf *b, int *y0, int *y1) { int n = 0, br = gdk_pixbuf_get_width(a), h = gdk_pixbuf_get_height(a), s = gdk_pixbuf_get_rowstride(a), k = gdk_pixbuf_get_n_channels(a); const guchar *p = gdk_pixbuf_read_pixels(a), *q = gdk_pixbuf_read_pixels(b); *y0 = -1; for (int y = 0; y < h; y++) for (int x = 0; x < br; x++) if (memcmp(p + y * s + x * k, q + y * s + x * k, 3)) { n++; if (*y0 < 0) *y0 = y; *y1 = y; } return n; }
static void woord(GString *s) { static const char *w[] = {"abc ", "terminal ", "ij\xc3\xab ", "\xe6\xbc\xa2\xe5\xad\x97", "e\xcc\x81 ", "\xe2\x94\x80\xe2\x94\x82", "____", "WWWW", "gjpqy", "\t"}; for (guint n = 1 + r(12); n; n--) g_string_append(s, w[r(G_N_ELEMENTS(w))]); }
static void stuk(GString *s, int rij, int kol) {
  switch (r(26)) {
    case 0: case 1: case 2: g_string_append_printf(s, "\033[%u;%uH", 1 + r(rij), 1 + r(kol)); woord(s); break;
    case 3: g_string_append_c(s, 'a' + r(26)); break;
    case 4: for (guint n = 1 + r(6); n; n--) g_string_append(s, "\r\n"); woord(s); break;
    case 5: g_string_append_printf(s, "\033[%u;%um", 30 + r(8), 40 + r(8)); break;
    case 6: g_string_append(s, r(2) ? "\033[0m" : "\033[1;3;4;7m"); break;
    case 7: g_string_append_printf(s, "\033[%uK", r(3)); break;
    case 8: g_string_append_printf(s, "\033[%uJ", r(3)); break;
    case 9: g_string_append_printf(s, "\033[%uL", 1 + r(5)); break;
    case 10: g_string_append_printf(s, "\033[%uM", 1 + r(5)); break;
    case 11: { guint a = 1 + r(rij - 2); g_string_append_printf(s, "\033[%u;%ur", a, a + 1 + r(rij - a)); break; }
    case 12: g_string_append(s, "\033[r"); break;
    case 13: g_string_append_printf(s, "\033[%u%c", 1 + r(4), r(2) ? 'S' : 'T'); break;
    case 14: g_string_append_printf(s, "\033[%u%c", 1 + r(9), "@PX"[r(3)]); break;
    case 15: g_string_append(s, r(2) ? "\033[?1049h" : "\033[?1049l"); break;
    case 16: g_string_append(s, r(4) ? "\033[?5l" : "\033[?5h"); break;
    case 17: g_string_append(s, r(3) ? "\033[?25h" : "\033[?25l"); break;
    case 18: g_string_append(s, "\033M\033M"); break;
    case 19: g_string_append(s, "\033D\033E"); break;
    case 20: g_string_append_printf(s, "\033[%u%c", 1 + r(6), "ABCD"[r(4)]); break;
    case 21: g_string_append(s, "\b\b \b"); break;
    case 22: for (int i = 0; i < kol + 9; i++) g_string_append_c(s, '0' + i % 10); break;
    case 23: g_string_append(s, r(2) ? "\0337" : "\0338"); break;
    case 24: g_string_append_printf(s, "\033[%u q", 1 + r(6) / 2 * 2 + 1); break;
    case 25: g_string_append(s, "\033]8;;http://a.b/\033\\link\033]8;;\033\\"); break; } }
int main(int n, char **a) {
  gtk_init(&n, &a); int stappen = n > 2 ? atoi(a[2]) : 100, fout = 0, y0, y1; const char *naam = n > 1 ? a[1] : "";
  GtkWidget *v = gtk_window_new(GTK_WINDOW_TOPLEVEL), *t = vte_terminal_new(); VteTerminal *vt = VTE_TERMINAL(t); PangoFontDescription *f = pango_font_description_from_string("DejaVu Sans Mono 11");
  vte_terminal_set_font(vt, f); vte_terminal_set_cursor_blink_mode(vt, VTE_CURSOR_BLINK_OFF); vte_terminal_set_size(vt, 80, 24); vte_terminal_set_scrollback_lines(vt, 500); gtk_container_add(GTK_CONTAINER(v), t); g_signal_connect(t, "draw", G_CALLBACK(teken), NULL); gtk_widget_show_all(v); rust(); rust();
  int rij = vte_terminal_get_row_count(vt), kol = vte_terminal_get_column_count(vt); double heel = (double)gtk_widget_get_allocated_width(t) * gtk_widget_get_allocated_height(t);
  for (int i = 0; i < 23; i++) vte_terminal_feed(vt, "The quick brown fox jumps over the lazy dog, line by line\r\n", -1); rust();
  const struct { const char *wat, *tekst; } p[] = {{"one letter", "x"}, {"a word", "hello there"}, {"a letter high up", "\033[5;10HA"}, {"a new line at the bottom", "\033[24;1H\r\nnext"}};
  for (guint i = 0; i < G_N_ELEMENTS(p); i++) { vlak = keer = 0; vte_terminal_feed(vt, p[i].tekst, -1); rust(); g_print("%s: %s: %.1f%% of the window in %d drawings\n", naam, p[i].wat, 100 * vlak / heel, keer); }
  { GdkPixbuf *g = beeld(v); GdkWindow *w = gtk_widget_get_window(v); Display *d = GDK_WINDOW_XDISPLAY(w); GC gc = XCreateGC(d, GDK_WINDOW_XID(w), 0, NULL); XSetForeground(d, gc, 0xff8800); XFillRectangle(d, GDK_WINDOW_XID(w), gc, 50, 50, 3, 2); XFlush(d); GdkPixbuf *h = beeld(v); int k = anders(g, h, &y0, &y1); gtk_widget_queue_draw(t); rust(); GdkPixbuf *i = beeld(v); g_print("%s: the comparison itself: 6 dots spoilt, %d seen; after drawing again %d differ\n", naam, k, anders(g, i, &y0, &y1)); if (k != 6) return 3; g_object_unref(g); g_object_unref(h); g_object_unref(i); }
  double deel = 0; int tel = 0;
  for (int i = 0; i < stappen; i++) { GString *s = g_string_new(NULL); for (guint m = 1 + r(5); m; m--) stuk(s, rij, kol); vlak = keer = 0; vte_terminal_feed(vt, s->str, s->len); rust(); deel += vlak / heel; tel += keer; GdkPixbuf *g = beeld(v); gtk_widget_queue_draw(t); rust(); GdkPixbuf *h = beeld(v); int k = anders(g, h, &y0, &y1);
    if (k) { fout++; if (fout <= 5) { char *e = g_strescape(s->str, NULL); g_print("%s: step %d: %d dots differ, lines %d to %d, after %s\n", naam, i, k, y0, y1, e); g_free(e); } } g_object_unref(g); g_object_unref(h); g_string_free(s, TRUE); }
  g_print("%s: %d steps, %d with a wrong picture; on average %.0f%% of the window drawn a step, %d drawings\n", naam, stappen, fout, 100 * deel / stappen, tel); return !!fout; }
