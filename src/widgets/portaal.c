/* portaal.c: tells programs whether the look is light or dark, and when it changes.
 * LibreOffice (and Qt and libadwaita) ask that only at the "desktop portal". The real one, xdg-desktop-portal, is three programs that all start at login; of it we need this one question.
 * D-Bus starts this when somebody asks (org.freedesktop.portal.Desktop.service in /usr/local/share); it answers from org.gnome.desktop.interface color-scheme, which anodizedos-uiterlijk writes.
 * When somebody installs the real one (flatpak does) that one is started instead. */
#include <gio/gio.h>
#include <unistd.h>
#define NS "org.freedesktop.appearance"
#define SLEUTEL "color-scheme"
#define PAD "/org/freedesktop/portal/desktop"
static const char xml[] = "<node><interface name='org.freedesktop.portal.Settings'>"
    "<method name='ReadAll'><arg type='as' direction='in'/><arg type='a{sa{sv}}' direction='out'/></method>"
    "<method name='Read'><arg type='s' direction='in'/><arg type='s' direction='in'/><arg type='v' direction='out'/></method>"
    "<method name='ReadOne'><arg type='s' direction='in'/><arg type='s' direction='in'/><arg type='v' direction='out'/></method>"
    "<signal name='SettingChanged'><arg type='s'/><arg type='s'/><arg type='v'/></signal><property name='version' type='u' access='read'/></interface></node>";
static GSettings *stand; static guint32 laatst;
static guint32 kleur(void) { g_autofree char *s = g_settings_get_string(stand, SLEUTEL); return !strcmp(s, "prefer-dark") ? 1 : !strcmp(s, "prefer-light") ? 2 : 0; }
static gboolean past(const char *wens)   /* "", the name itself, or a part of it with a star */
{
    size_t n = strlen(wens); return !n || !strcmp(wens, NS) || (n > 1 && wens[n - 1] == '*' && !strncmp(wens, NS, n - 1));
}
static void vraag(GDBusConnection *c, const char *wie, const char *pad, const char *iface, const char *m, GVariant *p, GDBusMethodInvocation *i, gpointer u)
{
    if (!strcmp(m, "ReadAll")) {
        g_autofree const char **w = NULL; g_variant_get(p, "(^a&s)", &w); gboolean ja = !w[0]; for (int k = 0; w[k]; k++) ja |= past(w[k]);
        GVariantBuilder b; g_variant_builder_init(&b, G_VARIANT_TYPE("a{sa{sv}}"));
        if (ja) { g_variant_builder_open(&b, G_VARIANT_TYPE("{sa{sv}}")); g_variant_builder_add(&b, "s", NS); g_variant_builder_open(&b, G_VARIANT_TYPE("a{sv}")); g_variant_builder_add(&b, "{sv}", SLEUTEL, g_variant_new_uint32(kleur())); g_variant_builder_close(&b); g_variant_builder_close(&b); }
        g_dbus_method_invocation_return_value(i, g_variant_new("(a{sa{sv}})", &b)); return;
    }
    const char *n, *k; g_variant_get(p, "(&s&s)", &n, &k);
    if (strcmp(n, NS) || strcmp(k, SLEUTEL)) { g_dbus_method_invocation_return_dbus_error(i, "org.freedesktop.portal.Error.NotFound", "Requested setting not found"); return; }
    GVariant *v = g_variant_new_uint32(kleur()); if (!strcmp(m, "Read")) v = g_variant_new_variant(v);   /* the old question gets its answer wrapped twice, everybody counts on that */
    g_dbus_method_invocation_return_value(i, g_variant_new("(v)", v));
}
static GVariant *eigenschap(GDBusConnection *c, const char *w, const char *p, const char *f, const char *n, GError **e, gpointer u) { return g_variant_new_uint32(2); }
static void anders(GSettings *s, const char *k, gpointer c)
{
    guint32 n = kleur(); if (n == laatst) return; laatst = n;
    g_dbus_connection_emit_signal(c, NULL, PAD, "org.freedesktop.portal.Settings", "SettingChanged", g_variant_new("(ssv)", NS, SLEUTEL, g_variant_new_uint32(n)), NULL);
}
static void bus(GDBusConnection *c, const char *n, gpointer u)
{
    static const GDBusInterfaceVTable t = { vraag, eigenschap, NULL, { 0 } }; GDBusNodeInfo *i = g_dbus_node_info_new_for_xml(xml, NULL);
    g_dbus_connection_register_object(c, PAD, i->interfaces[0], &t, NULL, NULL, NULL); laatst = kleur(); g_signal_connect(stand, "changed::" SLEUTEL, G_CALLBACK(anders), c);
}
static void weg(GDBusConnection *c, const char *n, gpointer lus) { g_main_loop_quit(lus); }
int main(void)
{
    static const char *echt[] = { "/usr/libexec/xdg-desktop-portal", "/usr/lib/xdg-desktop-portal" }; for (int k = 0; k < 2; k++) if (!access(echt[k], X_OK)) execl(echt[k], echt[k], NULL);
    GSettingsSchema *s = g_settings_schema_source_lookup(g_settings_schema_source_get_default(), "org.gnome.desktop.interface", TRUE); if (!s || !g_settings_schema_has_key(s, SLEUTEL)) return 1;
    stand = g_settings_new("org.gnome.desktop.interface"); GMainLoop *lus = g_main_loop_new(NULL, FALSE);
    g_bus_own_name(G_BUS_TYPE_SESSION, "org.freedesktop.portal.Desktop", G_BUS_NAME_OWNER_FLAGS_NONE, bus, NULL, weg, lus, NULL); g_main_loop_run(lus); return 0;
}
