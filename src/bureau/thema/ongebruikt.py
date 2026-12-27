#!/usr/bin/python3
"""ongebruikt.py ROOT CSS...: which class, id and widget names in the theme does nothing in the image ROOT ever use?
A name counts as used when it occurs anywhere in a program, library, script or (unpacked) resource file. Prints the unused names."""
import os, re, sys, zlib
from gi.repository import Gio, GLib
root, css = sys.argv[1], sys.argv[2:]
def names(f):
    s = re.sub(r'/\*.*?\*/', '', open(f).read(), flags=re.S); out = set()
    for sel in re.findall(r'([^{};]+)\{', s):
        if sel.strip().startswith('@'): continue
        out |= set(re.findall(r'[.#]?[A-Za-z_][\w-]*', re.sub(r':[\w-]+(\([^)]*\))?', '', sel)))
    return out
want = set().union(*map(names, css)); left = {n.lstrip('.#').encode() for n in want}
def look(b):
    for n in [n for n in left if n in b]: left.discard(n)
def res(b):
    o = b.find(b'GVariant')
    while o >= 0:
        try:
            r = Gio.Resource.new_from_data(GLib.Bytes.new(b[o:]))
            def walk(p):
                for c in r.enumerate_children(p, 0):
                    if c.endswith('/'): walk(p + c)
                    elif not c.endswith(('.svg', '.png')): look(r.lookup_data(p + c, 0).get_data())
            walk('/')
        except GLib.Error: pass
        o = b.find(b'GVariant', o + 8)
for d, ds, fs in os.walk(root):
    ds[:] = [x for x in ds if not (x == 'themes' and d.endswith('share'))]
    for f in fs:
        p = os.path.join(d, f)
        if os.path.islink(p) or not os.path.isfile(p) or f.startswith('libgtk-4') or not left: continue
        b = open(p, 'rb').read(); look(b); res(b)
print('\n'.join(sorted(n for n in want if n.lstrip('.#').encode() in left)))
