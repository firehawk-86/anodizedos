/* balk.c: the empty stretch of the AnodizedOS bar. A double click changes the bar's background: half (the theme's own) -> solid -> transparent -> half, like Omarchy's bar.
 * An internal xfce4-panel plugin, so it changes at once; the choice is kept in ~/.config/anodizedos/balk. The colour follows light and dark. */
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
static gboolean press(GtkWidget *w, GdkEventButton *e, gpointer u) {
    if (e->button != 1 || e->type != GDK_2BUTTON_PRESS) return FALSE; /* the right button keeps the bar's own menu */
    mode = (mode + 1) % 3; show();
    char *f = file(), *d = g_path_get_dirname(f); g_mkdir_with_parents(d, 0700); g_file_set_contents(f, names[mode], -1, NULL); g_free(d); g_free(f); return TRUE;
}
static gboolean size(GtkWidget *w, int n, gpointer u) { gtk_widget_set_size_request(w, 8, n); return TRUE; }
static void make(XfcePanelPlugin *p) {
    char *f = file(), *s = NULL; if (g_file_get_contents(f, &s, NULL, NULL)) { g_strstrip(s); for (int i = 0; i < 3; i++) if (!strcmp(s, names[i])) mode = i; } g_free(s); g_free(f);
    if (!ready) { ready = 1; g_signal_connect(gtk_settings_get_default(), "notify::gtk-theme-name", G_CALLBACK(show), NULL); }
    show(); xfce_panel_plugin_set_expand(p, TRUE);
    g_signal_connect(p, "size-changed", G_CALLBACK(size), NULL); g_signal_connect(p, "button-press-event", G_CALLBACK(press), NULL);
}
XFCE_PANEL_PLUGIN_REGISTER(make)
