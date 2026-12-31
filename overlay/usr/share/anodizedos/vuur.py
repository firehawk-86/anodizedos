"""vuur.py: the switch of the firewall, the same one in First Steps and in the window Firewall. It shows what the system says, also when the question for the password was closed."""
import os, subprocess, threading
from gi.repository import Gtk, GLib
def er(): return os.path.exists("/usr/sbin/nft")   # an updated system gets it with nftables
def fout(): return os.path.exists("/run/anodizedos-firewall-fout")   # it started without (some of) the rules of the owner
def aan(): return not subprocess.run(["systemctl", "is-active", "--quiet", "anodizedos-firewall.service"]).returncode
def schakelaar(na):
    """a switch; na(on, failed) is called after every change; s.kijk() looks again, for when it was changed elsewhere"""
    s = Gtk.Switch(active=aan(), valign=Gtk.Align.CENTER); s.bezig = False; s.was = (s.get_active(), fout())
    def klaar(r):
        x = aan(); s.was = (x, fout()); s.bezig = True; s.set_active(x); s.set_state(x); s.bezig = False; s.set_sensitive(True); r and s.grab_focus(); na(x, r is not None and r.returncode not in (0, 126, 127))   # 126, 127: the question for the password was closed
    def om(_, x):
        if s.bezig: return True
        s.set_sensitive(False); threading.Thread(target=lambda: GLib.idle_add(klaar, subprocess.run(["pkexec", "/usr/local/sbin/anodizedos-firewall", "aan" if x else "uit"], capture_output=True)), daemon=True).start(); return True
    def kijk(*_):
        if s.get_sensitive() and (aan(), fout()) != s.was: klaar(None)
    s.kijk = kijk; s.connect("state-set", om); return s
