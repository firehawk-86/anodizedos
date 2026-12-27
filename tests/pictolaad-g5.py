#!/usr/bin/python3
"""pictolaad-g5.py: (on the G5) milliseconds to load the icons a window usually needs, as drawing (SVG, made again in every program) and the same picture as PNG"""
import gi, time, os, tempfile; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk, GdkPixbuf
t = Gtk.IconTheme.get_default(); tot = [0, 0]; d = tempfile.mkdtemp()
for n, s in [('folder', 48), ('folder', 16), ('user-home', 16), ('text-x-generic', 48), ('image-x-generic', 48), ('drive-harddisk', 16), ('user-trash', 16), ('org.xfce.mousepad', 48), ('utilities-terminal', 48), ('document-open-symbolic', 16), ('edit-find-symbolic', 16), ('window-close-symbolic', 16), ('go-next-symbolic', 16), ('edit-copy', 16), ('document-save', 16), ('preferences-desktop', 32)]:
    i = t.lookup_icon(n, s, 0)
    if not i: print(n, s, '-'); continue
    a = time.perf_counter(); p = i.load_icon(); b = time.perf_counter(); f = f'{d}/x.png'; p.savev(f, 'png', [], []); c = time.perf_counter(); GdkPixbuf.Pixbuf.new_from_file(f); e = time.perf_counter()
    tot[0] += b - a; tot[1] += e - c; print('%-26s %2d  %5.1f  %4.1f  %s' % (n, s, (b - a) * 1000, (e - c) * 1000, i.get_filename().replace('/usr/share/icons/', '')))
print('together %.0f and %.0f ms' % (tot[0] * 1000, tot[1] * 1000)); os.remove(f); os.rmdir(d)
