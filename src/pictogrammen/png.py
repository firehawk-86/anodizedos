#!/usr/bin/python3
"""png.py OUT [THEME...]: ready-made PNG pictures of the icons in use, next to the SVG drawings; every program drew them again at each start.
Each picture goes to the theme its drawing comes from (THEME/png/SIZE), so the order in which GTK searches themes and names stays the same. Symbolic icons are left alone: GTK colours those itself."""
import gi, glob, os, re, sys
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GdkPixbuf
OUT = sys.argv[1]; ROOT = '/usr/share/icons'; SIZES = (16, 24, 32, 48); OURS = sys.argv[2:] or ['AnodizedOS-light', 'AnodizedOS-dark']
names = set()
for f in glob.glob('/usr/share/applications/**/*.desktop', recursive=True) + glob.glob('/usr/local/share/applications/*.desktop') + glob.glob('/usr/share/xfce4/panel/plugins/*.desktop'):
    names |= {m.strip() for m in re.findall(r'^Icon=([^/\n]+)$', open(f, errors='replace').read(), re.M)}
for f in ('/usr/share/mime/generic-icons', '/usr/share/mime/icons'):
    if os.path.exists(f): names |= {l.strip().split(':')[-1] for l in open(f)}
for t in OURS:                                                 # everything of our own that is not a program
    for d in ('places', 'devices', 'mimes', 'status'):
        names |= {os.path.basename(p)[:-4] for p in glob.glob(f'{ROOT}/{t}/{d}/*/*.svg')}
names |= set('''document-new document-open document-save document-save-as document-print document-properties edit-undo edit-redo edit-cut edit-copy edit-paste edit-delete edit-find
edit-find-replace edit-select-all go-previous go-next go-up go-down go-home go-jump view-refresh list-add list-remove window-close window-new tab-new process-stop application-exit help-about help-contents
help-browser preferences-system preferences-desktop dialog-information dialog-warning dialog-error dialog-question dialog-password system-search zoom-in zoom-out zoom-original view-fullscreen media-playback-start media-playback-pause'''.split())
names = sorted(n for n in names if n and '-symbolic' not in n); made = {}; total = 0
for t in OURS:
    th = Gtk.IconTheme.new(); th.set_custom_theme(t)
    for s in SIZES:
        for n in names:
            i = th.lookup_icon(n, s, 0); p = i and i.get_filename()
            if not p or not p.endswith('.svg') or not p.startswith(ROOT + '/'): continue
            of = p[len(ROOT) + 1:].split('/')[0]
            if of in ('hicolor', 'Adwaita') or os.path.basename(p)[:-4] != n: continue    # not ours to change; GTK found it under a shorter name
            d = f'{OUT}/{of}/png/{s}'; f = f'{d}/{n}.png'
            if os.path.lexists(f): continue
            os.makedirs(d, exist_ok=True); k = (of, s, os.path.realpath(p))
            if k in made: os.symlink(made[k], f); continue
            i.load_icon().savev(f, 'png', [], []); made[k] = n + '.png'; total += os.path.getsize(f)
for of in sorted({k[0] for k in made}):
    x = open(f'{ROOT}/{of}/index.theme').read()
    if 'png/16' not in x:
        z = [s for s in SIZES if os.path.isdir(f'{OUT}/{of}/png/{s}')]
        x = re.sub(r'^Directories=', 'Directories=' + ''.join(f'png/{s},' for s in z), x, count=1, flags=re.M).rstrip('\n') + '\n' + ''.join(f'\n[png/{s}]\nSize={s}\nType=Fixed\n' for s in z)
    open(f'{OUT}/{of}/index.theme', 'w').write(x)
print(f'{len(names)} names, {len(made)} pictures, {total // 1024} KB')
