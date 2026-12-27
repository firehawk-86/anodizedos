#!/usr/bin/python3
"""themalaad-g5.py [TIMES]: (on the G5) how long GTK 3 needs to read the theme, first time and the middle of TIMES more; for perf too"""
import ctypes, sys, time, os
os.environ.setdefault('DISPLAY', ':0'); n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
g = ctypes.CDLL('libgtk-3.so.0'); p = ctypes.c_void_p
t = time.perf_counter(); g.gtk_init_check(None, None); print('gtk_init %.0f ms' % ((time.perf_counter() - t) * 1000))
g.gtk_css_provider_new.restype = p; g.gtk_css_provider_load_from_resource.argtypes = [p, ctypes.c_char_p]; r = []
for i in range(n):
    c = g.gtk_css_provider_new(); t = time.perf_counter(); g.gtk_css_provider_load_from_resource(c, b'/org/gnome/theme/gtk.css'); r.append((time.perf_counter() - t) * 1000)
print('theme: first %.0f, middle %.0f ms' % (r[0], sorted(r)[len(r) // 2]))
