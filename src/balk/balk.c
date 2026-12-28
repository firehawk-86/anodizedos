/* balk.c: the empty stretch of the AnodizedOS bar. A double click changes the bar's background: half (the theme's own) -> solid -> transparent -> half, like Omarchy's bar.
 * An internal xfce4-panel plugin, so it changes at once; the choice is kept in ~/.config/anodizedos/balk. The colour follows light and dark.
 * With two of them in the bar, what stands between them comes in the middle of the screen, as far as there is room. Right click: arrange the bar (anodizedos-balk). */
#include <gtk/gtk.h>
#include <string.h>
#include <libxfce4panel/libxfce4panel.h>
static int ready, mode; /* 0 half, 1 solid, 2 transparent */
static const char *names[] = { "half", "vast", "doorzichtig" };
static char *file(void) { return g_build_filename(g_get_user_config_dir(), "anodizedos", "balk", NULL); }
static gboolean dark(void) { char *t = NULL; g_object_get(gtk_settings_get_default(), "gtk-theme-name", &t, NULL); gboolean d = t && strstr(t, "Dark"); g_free(t); return d; }
/* through the panel's own setting, because the menu and the icons are separate programs that get their background from there */
static void set(const char *name, GVariant *v) {
    static GDBusConnection *bus; if (!bus) bus = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, NULL); if (!bus) { g_variant_unref(g_variant_ref_sink(v)); return; }
    char *p = g_strconcat("/panels/panel-1/", name, NULL);
    g_dbus_connection_call(bus, "org.xfce.Xfconf", "/org/xfce/Xfconf", "org.xfce.Xfconf", "SetProperty", g_variant_new("(ssv)", "xfce4-panel", p, v), NULL, G_DBUS_CALL_FLAGS_NONE, -1, NULL, NULL, NULL); g_free(p);
}
static void show(void) {
    if (mode) { double d = dark() ? 31 / 255. : 246 / 255., a = mode == 1; if (!a) d = 0; GVariantBuilder b; g_variant_builder_init(&b, G_VARIANT_TYPE("av"));
        for (int i = 0; i < 4; i++) g_variant_builder_add(&b, "v", g_variant_new_double(i < 3 ? d : a)); set("background-rgba", g_variant_builder_end(&b)); }
    set("background-style", g_variant_new_uint32(mode ? 1 : 0)); /* 0 = the theme's own half transparent background */
}
/* A menu of our own: the one of the bar has our name as a title, and Move and Remove for this empty stretch, which would only break the middle. */
static void doe(GtkMenuItem *m, gpointer u) { g_spawn_command_line_async(u, NULL); }
static void menu(XfcePanelPlugin *p, GdkEventButton *e) {
    static GtkWidget *m; if (!m) { const char *t = g_get_language_names()[0]; gboolean nl = t && g_str_has_prefix(t, "nl"); m = gtk_menu_new();
        const char *w[][2] = { { nl ? "Balk indelen…" : "Arrange the bar…", "anodizedos-balk" }, { nl ? "Balkinstellingen…" : "Bar settings…", "xfce4-panel --preferences" } };
        for (int i = 0; i < 2; i++) { GtkWidget *k = gtk_menu_item_new_with_label(w[i][0]); g_signal_connect(k, "activate", G_CALLBACK(doe), (gpointer)w[i][1]); gtk_menu_shell_append(GTK_MENU_SHELL(m), k); } gtk_widget_show_all(m); }
    xfce_panel_plugin_popup_menu(p, GTK_MENU(m), NULL, (GdkEvent *)e);
}
static gboolean press(GtkWidget *w, GdkEventButton *e, gpointer u) {
    if (e->button == 3 && e->type == GDK_BUTTON_PRESS) { menu(XFCE_PANEL_PLUGIN(w), e); return TRUE; }
    if (e->button != 1 || e->type != GDK_2BUTTON_PRESS) return FALSE;
    mode = (mode + 1) % 3; show();
    char *f = file(), *d = g_path_get_dirname(f); g_mkdir_with_parents(d, 0700); g_file_set_contents(f, names[mode], -1, NULL); g_free(d); g_free(f); return TRUE;
}
/* The bar gives both stretches the same width, which is only the middle when left and right are equally wide. So right after it has given everybody a place, move what is between them.
 * In the same round, before anything is drawn: nothing jumps when the menu on the left gets longer or shorter. */
#define REK "anodizedos-rek"
static void place(GtkWidget *w, int dx, int dw) { GtkAllocation a; gtk_widget_get_allocation(w, &a); a.x += dx; a.width += dw; gtk_widget_size_allocate(w, &a); }
static void middle(GtkWidget *bar, GtkAllocation *b, gpointer u) {
    GList *all = gtk_container_get_children(GTK_CONTAINER(bar)), *l = NULL, *r = NULL, *i; GtkAllocation a, z;
    for (i = all; i; i = i->next) if (g_object_get_data(G_OBJECT(i->data), REK)) { if (!l) l = i; else if (!r) r = i; }
    if (r && b->width > b->height) {
        gtk_widget_get_allocation(l->data, &a); gtk_widget_get_allocation(r->data, &z); int from = a.x + a.width, wide = z.x - from, least = a.x + 8, most = z.x + z.width - 8 - wide, to = b->x + (b->width - wide) / 2, d;
        if (to > most) to = most; if (to < least) to = least; d = to - from;
        if (d && wide > 0 && most >= least) { place(l->data, 0, d); for (i = l->next; i != r; i = i->next) if (gtk_widget_get_visible(i->data)) place(i->data, d, 0); place(r->data, d, -d); }
    }
    g_list_free(all);
}
static void inbar(GtkWidget *w, GtkWidget *old, gpointer u) {
    GtkWidget *bar = gtk_widget_get_parent(w); if (!bar || !GTK_IS_CONTAINER(bar) || g_object_get_data(G_OBJECT(bar), REK)) return;
    g_object_set_data(G_OBJECT(bar), REK, bar); g_signal_connect_after(bar, "size-allocate", G_CALLBACK(middle), NULL);
}
static gboolean size(GtkWidget *w, int n, gpointer u) { gtk_widget_set_size_request(w, 8, n); return TRUE; }
static void make(XfcePanelPlugin *p) {
    char *f = file(), *s = NULL; if (g_file_get_contents(f, &s, NULL, NULL)) { g_strstrip(s); for (int i = 0; i < 3; i++) if (!strcmp(s, names[i])) mode = i; } g_free(s); g_free(f);
    if (!ready) { ready = 1; g_signal_connect(gtk_settings_get_default(), "notify::gtk-theme-name", G_CALLBACK(show), NULL); }
    show(); xfce_panel_plugin_set_expand(p, TRUE); g_object_set_data(G_OBJECT(p), REK, p); g_signal_connect(p, "parent-set", G_CALLBACK(inbar), NULL); inbar(GTK_WIDGET(p), NULL, NULL);
    g_signal_connect(p, "size-changed", G_CALLBACK(size), NULL); g_signal_connect(p, "button-press-event", G_CALLBACK(press), NULL);
}
XFCE_PANEL_PLUGIN_REGISTER(make)
