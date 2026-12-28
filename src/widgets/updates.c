/* updates.c: a small arrow in the bar, only there while updates are waiting, red when one of them is important; a click opens the update window. No timer and no process: it follows the list that updates-kijk writes. */
#include "widget.h"
#define LIJST "/var/lib/anodizedos/updates"
static GtkWidget *plaatje, *teken;
static void rood(gboolean aan) { /* important: red. A drawn arrow with an exclamation mark beside it, so it does not depend on the colour alone */
    static GtkCssProvider *p; GtkStyleContext *c = gtk_widget_get_style_context(plaatje);
    if (!p) { p = gtk_css_provider_new(); gtk_css_provider_load_from_data(p, "image.au-rood{color:#ff5a52;} label.au-rood{color:#ff5a52;font-weight:800;}", -1, NULL); gtk_style_context_add_provider_for_screen(gdk_screen_get_default(), GTK_STYLE_PROVIDER(p), 900); gtk_style_context_add_class(gtk_widget_get_style_context(teken), "au-rood"); }
    if (aan) gtk_style_context_add_class(c, "au-rood"); else gtk_style_context_remove_class(c, "au-rood"); gtk_widget_set_visible(teken, aan); }
static void instellen(void) { /* the list changed: one line for each update; behind a tab why it is important (updates-kijk) */
    char *s = NULL; int n = 0, erg = 0; if (!vak) return; if (g_file_get_contents(LIJST, &s, NULL, NULL)) { gboolean tab = FALSE; for (char *c = s; *c; c++) { if (*c == '\t' && !tab) { tab = TRUE; erg++; } if (*c == '\n') { n++; tab = FALSE; } } } g_free(s);
    char *t = n == 1 ? g_strdup(T("Er staat 1 update klaar", "1 update is ready")) : g_strdup_printf(T("Er staan %d updates klaar", "%d updates are ready"), n);
    if (erg) { char *u = erg == 1 ? g_strconcat(t, "\n", n == 1 ? T("Hij is belangrijk", "It is important") : T("1 daarvan is belangrijk", "1 of them is important"), NULL) : g_strdup_printf(T("%s\n%d daarvan zijn belangrijk", "%s\n%d of them are important"), t, erg); g_free(t); t = u; }
    gtk_widget_set_tooltip_text(vak, t); atk_object_set_name(gtk_widget_get_accessible(vak), t); g_free(t); rood(erg > 0); zicht(n > 0); }
static gboolean klik(GtkWidget *w, GdkEventButton *e, gpointer u) { if (e->button != 1 || e->type != GDK_BUTTON_PRESS) return FALSE; g_spawn_command_line_async("anodizedos-programmas updates", NULL); return TRUE; }
static gboolean maatje(XfcePanelPlugin *p, int n, gpointer u) { return TRUE; }
static void vakweg(GtkWidget *w, gpointer u) { vak = NULL; }
static void maak(XfcePanelPlugin *p) {
    taal(); plug = p; vak = gtk_event_box_new(); gtk_event_box_set_visible_window(GTK_EVENT_BOX(vak), FALSE); plaatje = gtk_image_new_from_icon_name("software-update-available-symbolic", GTK_ICON_SIZE_MENU); gtk_image_set_pixel_size(GTK_IMAGE(plaatje), 16); teken = gtk_label_new("!"); gtk_widget_set_no_show_all(teken, TRUE); GtkWidget *rij = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 1); gtk_widget_set_margin_start(rij, 6); gtk_widget_set_margin_end(rij, 6); gtk_box_pack_start(GTK_BOX(rij), plaatje, FALSE, FALSE, 0); gtk_box_pack_start(GTK_BOX(rij), teken, FALSE, FALSE, 0); gtk_container_add(GTK_CONTAINER(vak), rij);
    gtk_container_add(GTK_CONTAINER(p), vak); gtk_widget_show_all(vak); g_signal_connect(vak, "destroy", G_CALLBACK(vakweg), NULL); g_signal_connect(vak, "button-press-event", G_CALLBACK(klik), NULL); xfce_panel_plugin_add_action_widget(p, vak); g_signal_connect(p, "size-changed", G_CALLBACK(maatje), NULL); g_signal_connect(p, "free-data", G_CALLBACK(weg), NULL);
    if (g_file_test("/var/lib/anodizedos", G_FILE_TEST_IS_DIR)) { GFile *g = g_file_new_for_path(LIJST); wacht = g_file_monitor_file(g, G_FILE_MONITOR_WATCH_MOVES, NULL, NULL); if (wacht) g_signal_connect(wacht, "changed", G_CALLBACK(anders), NULL); g_object_unref(g); }
    instellen(); }
XFCE_PANEL_PLUGIN_REGISTER(maak)
