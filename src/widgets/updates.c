/* updates.c: a small arrow in the bar, only there while updates are waiting; a click opens the update window. No timer and no process: it follows the list that updates-kijk writes. */
#include "widget.h"
#define LIJST "/var/lib/anodizedos/updates"
static GtkWidget *plaatje;
static void instellen(void) { /* the list changed: one line for each update */
    char *s = NULL; int n = 0; if (!vak) return; if (g_file_get_contents(LIJST, &s, NULL, NULL)) for (char *c = s; *c; c++) n += *c == '\n'; g_free(s);
    char *t = n == 1 ? g_strdup(T("Er staat 1 update klaar", "1 update is ready")) : g_strdup_printf(T("Er staan %d updates klaar", "%d updates are ready"), n); gtk_widget_set_tooltip_text(vak, t); atk_object_set_name(gtk_widget_get_accessible(vak), t); g_free(t); zicht(n > 0); }
static gboolean klik(GtkWidget *w, GdkEventButton *e, gpointer u) { if (e->button != 1 || e->type != GDK_BUTTON_PRESS) return FALSE; g_spawn_command_line_async("anodizedos-programmas updates", NULL); return TRUE; }
static gboolean maatje(XfcePanelPlugin *p, int n, gpointer u) { return TRUE; }
static void vakweg(GtkWidget *w, gpointer u) { vak = NULL; }
static void maak(XfcePanelPlugin *p) {
    taal(); plug = p; vak = gtk_event_box_new(); gtk_event_box_set_visible_window(GTK_EVENT_BOX(vak), FALSE); plaatje = gtk_image_new_from_icon_name("software-update-available-symbolic", GTK_ICON_SIZE_MENU); gtk_image_set_pixel_size(GTK_IMAGE(plaatje), 16); gtk_widget_set_margin_start(plaatje, 6); gtk_widget_set_margin_end(plaatje, 6); gtk_container_add(GTK_CONTAINER(vak), plaatje);
    gtk_container_add(GTK_CONTAINER(p), vak); gtk_widget_show_all(vak); g_signal_connect(vak, "destroy", G_CALLBACK(vakweg), NULL); g_signal_connect(vak, "button-press-event", G_CALLBACK(klik), NULL); xfce_panel_plugin_add_action_widget(p, vak); g_signal_connect(p, "size-changed", G_CALLBACK(maatje), NULL); g_signal_connect(p, "free-data", G_CALLBACK(weg), NULL);
    if (g_file_test("/var/lib/anodizedos", G_FILE_TEST_IS_DIR)) { GFile *g = g_file_new_for_path(LIJST); wacht = g_file_monitor_file(g, G_FILE_MONITOR_WATCH_MOVES, NULL, NULL); if (wacht) g_signal_connect(wacht, "changed", G_CALLBACK(anders), NULL); g_object_unref(g); }
    instellen(); }
XFCE_PANEL_PLUGIN_REGISTER(maak)
