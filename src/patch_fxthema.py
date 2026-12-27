#!/usr/bin/python3 -I
"""patch_fxthema.py SRCDIR: Firefox sets "theme name" and "prefer dark" together, also when only one of them changes; GTK reads the whole theme again for each one that is set.
At every start (and every change between light and dark) that is four times the work instead of two: 0.4 s on a G5."""
import sys
f = sys.argv[1] + '/widget/gtk/nsLookAndFeel.cpp'; s = open(f).read()
if 'SetGtkThemeSettings' in s: print('already patched'); raise SystemExit
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
r("""void nsLookAndFeel::RestoreSystemTheme() {
""", """// GTK reloads the whole theme for each of these two settings that is set, even
// to the value it already has. Only touch what really changes, and remember
// what to reset later.
static bool sThemeNameOverridden = false;
static bool sPreferDarkOverridden = false;

static void SetGtkThemeSettings(const char* aName, bool aPreferDark) {
  GtkSettings* settings = gtk_settings_get_default();
  if (aName && !GetGtkTheme().Equals(aName)) {
    g_object_set(settings, "gtk-theme-name", aName, nullptr);
    sThemeNameOverridden = true;
  }
  if (GetPreferDarkTheme() != aPreferDark) {
    g_object_set(settings, "gtk-application-prefer-dark-theme",
                 gboolean(aPreferDark), nullptr);
    sPreferDarkOverridden = true;
  }
}

void nsLookAndFeel::RestoreSystemTheme() {
""")
r("""    sGtkSettingsResetProperty(settings, "gtk-theme-name");
    sGtkSettingsResetProperty(settings, "gtk-application-prefer-dark-theme");
""", """    if (sThemeNameOverridden) {
      sGtkSettingsResetProperty(settings, "gtk-theme-name");
    }
    if (sPreferDarkOverridden) {
      sGtkSettingsResetProperty(settings, "gtk-application-prefer-dark-theme");
    }
    sThemeNameOverridden = sPreferDarkOverridden = false;
""")
r("""bool nsLookAndFeel::ConfigureAltTheme() {
  GtkSettings* settings = gtk_settings_get_default();
""", """bool nsLookAndFeel::ConfigureAltTheme() {
""")
r("""      g_object_set(settings, "gtk-theme-name", potentialLightThemeName.get(),
                   "gtk-application-prefer-dark-theme", !mSystemTheme.mIsDark,
                   nullptr);
""", """      SetGtkThemeSettings(potentialLightThemeName.get(), !mSystemTheme.mIsDark);
""")
r("""  g_object_set(settings, "gtk-application-prefer-dark-theme",
               !mSystemTheme.mIsDark, nullptr);
""", """  SetGtkThemeSettings(nullptr, !mSystemTheme.mIsDark);
""")
r("""  g_object_set(settings, "gtk-theme-name", "Adwaita",
               "gtk-application-prefer-dark-theme", !mSystemTheme.mIsDark,
               nullptr);
""", """  SetGtkThemeSettings("Adwaita", !mSystemTheme.mIsDark);
""")
r("""    g_object_set(settings, "gtk-theme-name", "Adwaita-dark", nullptr);
""", """    SetGtkThemeSettings("Adwaita-dark", !mSystemTheme.mIsDark);
""")
i = s.index('    GtkSettings* settings = gtk_settings_get_default();\n    if (mSystemTheme.mName == mAltTheme.mName) {'); j = s.index('    mSystemThemeOverridden = true;', i)
s = s[:i] + """    // Leaves gtk-theme-name alone when it is the same, so we can still get
    // notified from notify::gtk-theme-name if the user changes the theme.
    SetGtkThemeSettings(mAltTheme.mName.get(), mAltTheme.mPreferDarkTheme);
""" + s[j:]
open(f, 'w').write(s); print('patched')
