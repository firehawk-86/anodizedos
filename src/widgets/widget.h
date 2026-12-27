/* widget.h: what the two bar widgets of AnodizedOS (meters.c, weer.c) share. They are internal plugins of xfce4-panel: no process of their own.
 * Choices are kept in ~/.config/anodizedos/widgets.ini and followed at once when another window (first steps, Menu Bar) changes them. A widget that is off is hidden and has no timer. */
#include <gtk/gtk.h>
#include <gio/gio.h>
#include <gio/gdesktopappinfo.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include <glib/gstdio.h>
#include <libxfce4panel/libxfce4panel.h>
static gboolean nl; static XfcePanelPlugin *plug; static GtkWidget *vak, *pop; static guint klok; static GFileMonitor *wacht;
#define T(a, b) (nl ? (a) : (b))
static void taal(void) { const char *l = g_get_language_names()[0]; nl = l && g_str_has_prefix(l, "nl"); }
static char *ini(void) { return g_build_filename(g_get_user_config_dir(), "anodizedos", "widgets.ini", NULL); }
static GKeyFile *lees(void) { GKeyFile *k = g_key_file_new(); char *f = ini(); g_key_file_load_from_file(k, f, G_KEY_FILE_KEEP_COMMENTS, NULL); g_free(f); return k; }
static void bewaar(GKeyFile *k) { char *f = ini(), *d = g_path_get_dirname(f); g_mkdir_with_parents(d, 0700); g_key_file_save_to_file(k, f, NULL); g_free(d); g_free(f); g_key_file_free(k); }
static gboolean ja(GKeyFile *k, const char *g, const char *s, gboolean anders) { GError *e = NULL; gboolean v = g_key_file_get_boolean(k, g, s, &e); if (e) { g_error_free(e); return anders; } return v; }
static GtkWidget *tekst(const char *s, const char *klas, double x) {
    GtkWidget *l = gtk_label_new(s); gtk_label_set_xalign(GTK_LABEL(l), x); if (klas) gtk_style_context_add_class(gtk_widget_get_style_context(l), klas); return l; }
static void stijl(void) {
    static gboolean klaar; if (klaar) return; klaar = TRUE; GtkCssProvider *p = gtk_css_provider_new();
    gtk_css_provider_load_from_data(p, ".aw-pop{padding:14px 16px;}.aw-kop{font-weight:700;}.aw-groot{font-size:30px;font-weight:300;}.aw-zacht{opacity:.62;}.aw-klein{font-size:11px;opacity:.62;}.aw-getal{font-feature-settings:\"tnum\";}", -1, NULL);
    gtk_style_context_add_provider_for_screen(gdk_screen_get_default(), GTK_STYLE_PROVIDER(p), 600); g_object_unref(p); }
static void popweg(GtkWidget *w, gpointer u) { if (pop == w) pop = NULL; }
/* the window under the widget; the bar places it, and closes it at Escape or a click elsewhere */
static GtkWidget *venster(int breed) {
    stijl(); pop = gtk_window_new(GTK_WINDOW_TOPLEVEL); gtk_window_set_decorated(GTK_WINDOW(pop), FALSE); gtk_window_set_resizable(GTK_WINDOW(pop), FALSE); gtk_window_set_skip_taskbar_hint(GTK_WINDOW(pop), TRUE);
    gtk_window_set_type_hint(GTK_WINDOW(pop), GDK_WINDOW_TYPE_HINT_UTILITY); g_signal_connect(pop, "destroy", G_CALLBACK(popweg), NULL); g_signal_connect(pop, "hide", G_CALLBACK(gtk_widget_destroy), NULL);
    GtkWidget *f = gtk_frame_new(NULL), *b = gtk_box_new(GTK_ORIENTATION_VERTICAL, 6); gtk_style_context_add_class(gtk_widget_get_style_context(b), "aw-pop"); gtk_widget_set_size_request(b, breed, -1);
    gtk_container_add(GTK_CONTAINER(f), b); gtk_container_add(GTK_CONTAINER(pop), f); return b; }
static void toon(void) { gtk_widget_show_all(gtk_bin_get_child(GTK_BIN(pop))); xfce_panel_plugin_popup_window(plug, GTK_WINDOW(pop), vak); }
static void instellen(void);  /* read the choices, start or stop */
/* The bar shows a plugin once more after it was made, which undid our hiding at the first login: so look again whenever it appears. */
static gboolean gewenst; static guint nakijk;
static gboolean kijkna(gpointer u) { nakijk = 0; if (plug && gtk_widget_get_visible(GTK_WIDGET(plug)) != gewenst) gtk_widget_set_visible(GTK_WIDGET(plug), gewenst); return G_SOURCE_REMOVE; }
static void opnieuw(GtkWidget *w, gpointer u) { if (!nakijk) nakijk = g_idle_add_full(G_PRIORITY_LOW, kijkna, NULL, NULL); }
static void zicht(gboolean a) { static gboolean vast; gewenst = a; if (!vast) { vast = TRUE; g_signal_connect(plug, "map", G_CALLBACK(opnieuw), NULL); g_signal_connect(plug, "show", G_CALLBACK(opnieuw), NULL); } gtk_widget_set_visible(GTK_WIDGET(plug), a); if (vak) gtk_widget_set_visible(vak, a); /* so the bar shows nothing at all when it brings the plugin back for a moment */ opnieuw(NULL, NULL); }
static void anders(GFileMonitor *m, GFile *a, GFile *b, GFileMonitorEvent e, gpointer u) { if (e == G_FILE_MONITOR_EVENT_CHANGES_DONE_HINT || e == G_FILE_MONITOR_EVENT_DELETED || e == G_FILE_MONITOR_EVENT_RENAMED || e == G_FILE_MONITOR_EVENT_MOVED_IN) instellen(); }
static void volg(void) { char *f = ini(), *d = g_path_get_dirname(f); g_mkdir_with_parents(d, 0700); GFile *g = g_file_new_for_path(f); wacht = g_file_monitor_file(g, G_FILE_MONITOR_WATCH_MOVES, NULL, NULL); if (wacht) g_signal_connect(wacht, "changed", G_CALLBACK(anders), NULL); g_object_unref(g); g_free(d); g_free(f); }
static void weg(XfcePanelPlugin *p, gpointer u) { if (nakijk) g_source_remove(nakijk); nakijk = 0; plug = NULL; if (klok) g_source_remove(klok); klok = 0; if (pop) gtk_widget_destroy(pop); if (wacht) g_object_unref(wacht); wacht = NULL; }
static void start(const char *bestand, const char *anders_) { /* open a program by its menu file */
    GDesktopAppInfo *a = g_desktop_app_info_new(bestand); if (a) { g_app_info_launch(G_APP_INFO(a), NULL, NULL, NULL); g_object_unref(a); } else if (anders_) g_spawn_command_line_async(anders_, NULL); }
