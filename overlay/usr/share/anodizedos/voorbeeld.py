"""voorbeeld.py: the small pictures of light, dark and auto, for the appearance window and the installer"""
import gi; gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
def preview(kind, w=150, h=94):
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); c = cairo.Context(s)
    def half(x0, x1, dark):
        c.save(); c.rectangle(x0, 0, x1 - x0, h); c.clip()
        g = cairo.LinearGradient(0, 0, w, h)
        for p, col in ((0, (.25, .26, .30) if dark else (.90, .91, .93)), (1, (.10, .11, .13) if dark else (.66, .68, .72))): g.add_color_stop_rgb(p, *col)
        c.set_source(g); c.paint(); c.set_source_rgba(*((.1, .1, .1, .8) if dark else (1, 1, 1, .8))); c.rectangle(0, 0, w, 8); c.fill()
        c.set_source_rgb(*((.17, .17, .18) if dark else (.97, .97, .97))); c.rectangle(22, 22, 106, 58); c.fill()
        for i, col in enumerate(((1, .37, .34), (1, .74, .18), (.16, .79, .25))): c.set_source_rgb(*col); c.arc(30 + 9 * i, 30, 3, 0, 7); c.fill()
        c.set_source_rgb(.17, .41, .69); c.rectangle(30, 42, 40, 7); c.fill(); c.set_source_rgb(*((.35, .35, .36) if dark else (.82, .82, .84))); c.rectangle(30, 54, 86, 5); c.fill(); c.rectangle(30, 64, 70, 5); c.fill(); c.restore()
    if kind == "auto": half(0, w // 2, False); half(w // 2, w, True)
    else: half(0, w, kind == "donker")
    return Gtk.Image.new_from_surface(s)
