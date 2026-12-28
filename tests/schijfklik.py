"""schijfklik.py: (in an X server, with xdotool) the page of the installer where you choose the disk, with real mouse clicks. Nothing is erased: the list is made up and the start of the copying only prints.
One click on a disk may only choose it. Seen in 26 before it went out: one click went on to "Erase this disk?" by itself, with the red button in the place of Next."""
import subprocess, sys
P = "/work/overlay/usr/local/sbin/anodizedos-install-venster"; sys.path.insert(0, "/work/overlay/usr/local/sbin"); sys.argv = ["x"]; src = open(P).read(); m = {"__name__": "proef", "__file__": P}; exec(src[:src.rindex("W(); Gtk.main()")], m); Gtk, GLib = m["Gtk"], m["GLib"]; fout = 0; gewist = []
def rust(t):
    e = GLib.get_monotonic_time() + t * 1e6
    while GLib.get_monotonic_time() < e:
        while Gtk.events_pending(): Gtk.main_iteration()
        GLib.usleep(4000)
echt = subprocess.run; m["subprocess"].run = lambda c, **k: type("R", (), {"stdout": '[{"path":"/dev/none","id":"x","model":"TEST DISK","size":21000000000,"tran":"ata","parts":["ext4 Data"]}]', "returncode": 0})() if c[-1:] == ["--list"] else echt(c, **k)
w = m["W"](); w.work = lambda *a: gewist.append(1); rust(1)
def zoek(o, r): isinstance(o, Gtk.ListBox) and r.append(o); isinstance(o, Gtk.Container) and [zoek(c, r) for c in o.get_children()]; return r
def plek(q, dx, dy): x, y = q.translate_coordinates(w, dx, dy); _, ox, oy = w.get_window().get_origin(); return str(ox + x), str(oy + y)
def klik(q, dx, dy, n=1): x, y = plek(q, dx, dy); echt(["xdotool", "mousemove", x, y, "click", "--repeat", str(n), "--delay", "90", "1"]); rust(.7)
def rij(): return zoek(w.st.get_visible_child(), [])[0].get_row_at_index(0)
def zeg(wat, goed): global fout; fout += not goed; print("ok  " if goed else "FAIL", wat, "(page: %s)" % w.st.get_visible_child_name())
nu = lambda: w.st.get_visible_child_name()
l = zoek(w.st.get_visible_child(), [])[0]; klik(l.get_row_at_index(2), 100, 12); zeg("one click on a language only chooses it", nu() == "welcome" and l.get_selected_row().get_index() == 2)
w.disks(); rust(1); klik(rij(), 200, 30); zeg("one click on the disk only chooses it", nu() == "disk" and w.next.get_sensitive())
klik(w.next, 20, 10); zeg("Next goes to the question", nu() == "confirm"); klik(w.next, 20, 10); zeg("a second click there at once erases nothing", nu() == "confirm" and not gewist)
rust(1.6); klik(w.next, 20, 10); zeg("the red button works after its pause", bool(gewist)); gewist.clear()
w.disks(); rust(1); klik(rij(), 200, 30, 2); zeg("a double click goes to the question and erases nothing", nu() == "confirm" and not gewist)
w.disks(); rust(1); klik(rij(), 200, 30); echt(["xdotool", "key", "Return"]); rust(.7); zeg("Enter on the chosen disk goes to the question", nu() == "confirm" and not gewist)
print("GOOD" if not fout else "NOT GOOD"); sys.exit(fout > 0)
