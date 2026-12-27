#!/bin/bash
# pictoab-g5.sh DIR: (on the G5) processor time of a few programs with and without the ready-made icons in DIR/share/icons, in turns, on an invisible screen
export DISPLAY=:8 LC_ALL=C; /tmp/kan/Xvfb :8 -screen 0 1920x1200x24 -nolisten tcp >/dev/null 2>&1 & V=$!; sleep 2; D=$1
dbus-run-session -- python3 -I - "$D" 2>/tmp/kan/pictoab.log <<'X'
import os, resource, subprocess, sys, statistics as st
# with DIR the editor also gets the setting old-style-menu=false
P = {'settings': ['xfce4-settings-manager'], 'files': ['thunar', '/usr/share/applications'], 'editor': ['sh', '-c', 'case $XDG_DATA_DIRS in $0*) export GSETTINGS_BACKEND=keyfile;; *) export GSETTINGS_BACKEND=memory;; esac; exec mousepad --disable-server', sys.argv[1]]}; R = {}
def cpu(): u = resource.getrusage(resource.RUSAGE_CHILDREN); return (u.ru_utime + u.ru_stime) * 1000
h = '/tmp/kan/pichome'; os.makedirs(h + '/.config/gtk-3.0', exist_ok=True); open(h + '/.config/gtk-3.0/settings.ini', 'w').write('[Settings]\ngtk-theme-name=WhiteSur-Light\ngtk-icon-theme-name=AnodizedOS-light\n')
os.makedirs(h + '/.config/glib-2.0/settings', exist_ok=True); open(h + '/.config/glib-2.0/settings/keyfile', 'w').write('[org/xfce/mousepad/preferences/window]\nold-style-menu=false\n')
for r in range(3):
    for k in (('svg', 'png') if r % 2 else ('png', 'svg')):
        e = dict(os.environ, HOME=h, XDG_CONFIG_HOME=h + '/.config', XDG_DATA_DIRS=(sys.argv[1] + '/share:' if k == 'png' else '') + '/usr/local/share:/usr/share', GTK_MODULES='')
        for n, c in P.items():
            a = cpu(); subprocess.run(['timeout', '2.6'] + c, env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); R.setdefault((n, k), []).append(cpu() - a)
for n in P: print('%-9s svg %4.0f  png %4.0f ms' % (n, st.median(R[n, 'svg'][1:]), st.median(R[n, 'png'][1:])), [round(x) for x in R[n, 'svg']], [round(x) for x in R[n, 'png']])
X
kill $V; grep -A9 Traceback /tmp/kan/pictoab.log; exit 0
