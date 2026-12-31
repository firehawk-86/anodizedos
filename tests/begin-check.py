#!/usr/bin/python3
"""begin-check.py: First Steps asks xfconfd for its settings over the bus; this compares every answer with xfconf-query, and tries the bar of an older version that gets the widgets put in.
podman run --rm -v $PWD:/w:ro -v $PWD/overlay/etc/xdg:/etc/xdg:ro localhost/poweros-installproef dbus-run-session python3 /w/tests/begin-check.py"""
import re, subprocess, sys, os
s = open("/w/overlay/usr/local/bin/anodizedos-begin").read(); from gi.repository import Gio, GLib
G = {"subprocess": subprocess, "Gio": Gio, "GLib": GLib, "start": lambda *a: G.setdefault("gestart", []).append(a)}
exec(s[s.index("def xf("):s.index("class Ini:")] + s[s.index("def in_de_balk("):s.index("\n\n", s.index("def in_de_balk(")) if "\n\n" in s[s.index("def in_de_balk("):] else None].split("\nclass ")[0].split("\ndef groep")[0], G)
def q(k, p): r = subprocess.run(["xfconf-query", "-c", k, "-p", p], capture_output=True, text=True); return None if r.returncode else "\n".join(r.stdout.strip().split("\n\n", 1)[-1].splitlines())
fout = n = 0
for k in ("xfce4-screensaver", "xfce4-panel", "xsettings", "xfwm4"):
    for p in subprocess.run(["xfconf-query", "-c", k, "-l"], capture_output=True, text=True).stdout.split() + ["/is/er/niet"]:
        a, b = G["xf"](k, p), q(k, p); n += 1
        if a != b and not (re.fullmatch(r"-?\d+\.\d+", b or "") and abs(float(a) - float(b)) < 1e-4): fout += 1; print("DIFFERENT", k, p, repr(a), repr(b))
print(f"{n} settings compared, {fout} different")
for w in ("true", "false"): G["xf"]("xfce4-screensaver", "/saver/enabled", w == "true", "bool"); assert G["xf"]("xfce4-screensaver", "/saver/enabled") == w
G["xf"]("xfce4-screensaver", "/saver/idle-activation/delay", "15", "int"); assert G["xf"]("xfce4-screensaver", "/saver/idle-activation/delay") == "15"
ids = [i for i in q("xfce4-panel", "/panels/panel-1/plugin-ids").splitlines()]; oud = [i for i in ids if q("xfce4-panel", f"/plugins/plugin-{i}") not in ("anodmeters", "anodweer")]
subprocess.run(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/plugin-ids", "-a"] + [x for i in oud for x in ("-t", "int", "-s", i)], check=True); G["in_de_balk"]()
nu = [q("xfce4-panel", f"/plugins/plugin-{i}") for i in q("xfce4-panel", "/panels/panel-1/plugin-ids").splitlines()]; ok = nu.count("anodmeters") == nu.count("anodweer") == 1 and nu.index("anodweer") + 1 == nu.index("systray") and len(nu) == len(oud) + 2
print("old bar gets the widgets:", "good" if ok else "WRONG", nu); print("BEGIN " + ("GOOD" if ok and not fout else "WRONG")); sys.exit(not ok or bool(fout))
