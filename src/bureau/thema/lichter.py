#!/usr/bin/python3
"""lichter.py THEMES OUT [NAMES]: makes the GTK 3 theme files of THEMES/WhiteSur-* lighter: rules which can only match widgets of programs that are
not in the image (names in ongebruikt.txt, made by ongebruikt.py) go out, nothing else changes. Writes OUT/<theme>/gtk-3.0/gtk.gresource."""
import os, re, subprocess, sys, tempfile
from gi.repository import Gio
here = os.path.dirname(os.path.abspath(__file__)); src, out = sys.argv[1:3]
gone = set(open(sys.argv[3] if len(sys.argv) > 3 else here + '/ongebruikt.txt').read().split())
def split(s):  # at the commas outside brackets
    r, d, c = [], 0, ''
    for ch in s:
        d += (ch == '(') - (ch == ')')
        if ch == ',' and d == 0: r.append(c); c = ''
        else: c += ch
    return r + [c]
def dead(sel):
    s = sel
    while re.search(r':not\([^()]*\)', s): s = re.sub(r':not\([^()]*\)', '', s)  # "not a nautilus window" is true for everybody
    return any(n in gone for n in re.findall(r'[.#]?[A-Za-z_][\w-]*', re.sub(r':[\w-]+(\([^()]*\))?', ' ', s)))
def css(t):
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S); o, i, n = [], 0, [0, 0]
    while True:
        a = t.find('{', i)
        if a < 0: o.append(t[i:]); break
        k, d = a + 1, 1
        while d: d += {'{': 1, '}': -1}.get(t[k], 0); k += 1
        head, body = t[i:a], t[a:k]; m = head.rfind(';') + 1; pre, sel = head[:m], head[m:]; i = k; o.append(pre)
        if sel.strip().startswith('@'): o.append(sel + body); continue
        parts = split(sel); keep = [p for p in parts if not dead(p)]; n[0] += len(parts); n[1] += len(keep)
        if keep: o.append(('\n' if keep[0] is not parts[0] else '') + ','.join(keep) + body)
    print('   %d of %d selectors stay, %d of %d bytes' % (n[1], n[0], len(''.join(o)), len(t))); return ''.join(o)
for th in sorted(os.listdir(src)):
    f = '%s/%s/gtk-3.0/gtk.gresource' % (src, th)
    if not os.path.exists(f): continue
    print(th); r = Gio.Resource.load(f); tmp = tempfile.mkdtemp(); lines = []
    def walk(p):
        for c in r.enumerate_children(p, 0):
            if c.endswith('/'): walk(p + c); continue
            b = r.lookup_data(p + c, 0).get_data(); fl = r.get_info(p + c, 0)[2]
            if c.endswith('.css'): b = css(b.decode()).encode()
            os.makedirs(tmp + p, exist_ok=True); open(tmp + p + c, 'wb').write(b); lines.append((p, c, fl & 1))
    walk('/'); x = '<?xml version="1.0" encoding="UTF-8"?>\n<gresources>\n'
    for p, c, z in lines: x += ' <gresource prefix="%s"><file alias="%s"%s>%s</file></gresource>\n' % (p, c, ' compressed="true"' if z else '', (p + c)[1:])
    open(tmp + '/t.xml', 'w').write(x + '</gresources>\n'); os.makedirs('%s/%s/gtk-3.0' % (out, th), exist_ok=True); g = '%s/%s/gtk-3.0/gtk.gresource' % (out, th)
    subprocess.run(['glib-compile-resources', '--sourcedir=' + tmp, '--target=' + g, tmp + '/t.xml'], check=True); print('   %d files, %d -> %d bytes' % (len(lines), os.path.getsize(f), os.path.getsize(g)))
