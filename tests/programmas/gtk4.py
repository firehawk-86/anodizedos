import sys, gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, GLib
print("gtk", Gtk.get_major_version(), Gtk.get_minor_version(), Gtk.get_micro_version(), sys.argv[1:], flush=True)
def go(a):
    st = Gtk.Settings.get_default(); print("theme", st.get_property("gtk-theme-name"), "dark", st.get_property("gtk-application-prefer-dark-theme"), "scheme", st.get_property("gtk-interface-color-scheme"), flush=True)
    if "dark" in sys.argv[1]: st.set_property("gtk-application-prefer-dark-theme", True)
    if "light" in sys.argv[1]: st.set_property("gtk-application-prefer-dark-theme", False)
    if "schm" in sys.argv[1]: st.set_property("gtk-interface-color-scheme", Gtk.InterfaceColorScheme.DARK)
    w = Gtk.ApplicationWindow(application=a, title="GTK4 " + " ".join(sys.argv[1:])); w.set_default_size(420, 300)
    b = Gtk.Box(orientation=1, spacing=10, margin_top=12, margin_start=12, margin_end=12); w.set_child(b)
    b.append(Gtk.Label(label="Text on the window background")); e = Gtk.Entry(); e.set_text("entry"); b.append(e); b.append(Gtk.Button(label="Button")); s = Gtk.Button(label="Suggested"); s.add_css_class("suggested-action"); b.append(s); b.append(Gtk.Switch(active=True, halign=1)); p = Gtk.ProgressBar(fraction=.6); b.append(p)
    w.present(); GLib.timeout_add_seconds(1, lambda: print("renderer", type(w.get_renderer()).__name__, flush=True))
a = Gtk.Application(); a.connect("activate", go); GLib.timeout_add_seconds(40, a.quit); a.run([])
