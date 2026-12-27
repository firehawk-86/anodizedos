# drives the page itself: type, look which place is chosen
import sys,subprocess; sys.argv=["x","en_US.UTF-8"]; src=open("/work/overlay/usr/local/sbin/anodizedos-install-venster").read(); i=src.rindex("Gtk.main()") if "Gtk.main()" in src else len(src); m={"__name__":"proef"}
exec(src[:src.index("class W(")],m); body=src[src.index("class W("):]; k=[l for l in body.split("\n")]; e=next((n for n,l in enumerate(k) if n and l and not l[0].isspace()),len(k)); exec("\n".join(k[:e]),m)
Gtk,GLib=m["Gtk"],m["GLib"]; w=m["W"]()
def rust():
    for _ in range(40):
        while Gtk.events_pending(): Gtk.main_iteration()
        GLib.usleep(3000)
def vind(o,t,uit):
    if isinstance(o,t): uit.append(o)
    if isinstance(o,Gtk.Container): [vind(c,t,uit) for c in o.get_children()]
    return uit
rust(); q=vind(w,Gtk.SearchEntry,[])[0]; v=vind(w,Gtk.TreeView,[])[0]; fout=0
def is_(naam,wil,knop=True):
    global fout; rust(); goed=w.zone==wil and w.next.get_sensitive()==knop; fout+=not goed; print("ok  " if goed else "FAIL",naam,"->",w.zone,"Next" if w.next.get_sensitive() else "no Next")
def typ(t):
    for n in range(len(t)+1): q.set_text(t[:n]); rust()
is_("start",'America/New_York'); typ("utrecht"); is_("utrecht",'America/New_York',False); q.set_text(""); is_("cleared",'America/New_York'); typ("amst"); is_("amst",'Europe/Amsterdam'); q.set_text(""); is_("cleared",'Europe/Amsterdam')
typ("germany"); is_("germany",'Europe/Berlin'); v.get_selection().select_path(Gtk.TreePath.new_from_indices([1])); is_("click on the second",'Europe/Busingen'); typ("xyz"); is_("xyz",'Europe/Busingen',False); q.set_text(""); is_("cleared",'Europe/Busingen')
q.set_text("kiev"); rust(); print("kiev:",len(v.get_model())); q.set_text("BRUSSEL"); is_("BRUSSEL",'Europe/Brussels'); w.look(); w.region(); rust(); is_("next page and back",'Europe/Brussels'); print("ALL GOOD" if not fout else "NOT GOOD")
