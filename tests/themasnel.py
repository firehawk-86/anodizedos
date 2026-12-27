#!/usr/bin/python3
# themasnel.py [CSS FILE...]: (on the G5) how long GTK 3 needs to read a theme's CSS; without arguments the installed themes and Adwaita
import gi,sys,time,glob,os; gi.require_version('Gtk','3.0'); from gi.repository import Gtk,Gio
def t(f,n=3):
    r=[]
    for i in range(n): p=Gtk.CssProvider(); s=time.time(); (p.load_from_path(f) if f[0]=='/' else p.load_from_resource(f)); r.append(time.time()-s)
    return min(r)*1000
Gtk.init([]); L=sys.argv[1:]
if L:
    for f in L:
        try: print('%6.0f ms  %s'%(t(f),f))
        except Exception as e: print(f,e)
else:
    print('theme now:',Gtk.Settings.get_default().props.gtk_theme_name)
    for f in sorted(glob.glob('/usr/share/themes/WhiteSur-*/gtk-3.0/gtk*.css')): print('%6.0f ms  %7d bytes  %s'%(t(f),os.path.getsize(os.path.realpath(f)),f))
    a=Gtk.CssProvider.get_named; s=time.time(); a('Adwaita',None); print('%6.0f ms  Adwaita (built in)'%((time.time()-s)*1000))
