#!/usr/bin/python3
"""klik-venster.py [ID ...]: start every program in the menu as the user would, and measure how long it takes until its window is there. Runs INSIDE the emulated Mac, in the session of the test account (tests/klik-venster.sh).
Reason: Help opened in the browser and nobody had measured that; the owner noticed it (2026-12-31). An emulated G5 is several times slower than a real one, so compare with the first line (Thunar), not with a clock.
Prints: seconds, times Thunar, name, title of the window, its programs; NOTHING when no window came within the time."""
import os, re, subprocess, sys, time, glob
os.environ.setdefault("DISPLAY", ":0"); os.environ.setdefault("DBUS_SESSION_BUS_ADDRESS", f"unix:path=/run/user/{os.getuid()}/bus")
import gi; gi.require_version("Gdk", "3.0"); from gi.repository import Gio, GLib
MAX = int(os.environ.get("MAX", 90))
sys.stdout = os.fdopen(os.dup(1), "w"); n = os.open("/dev/null", os.O_WRONLY); os.dup2(n, 1); os.dup2(n, 2)   # the programs do not get our output: one that stays kept the ssh line open and the test hung
def x(*a): return subprocess.run(["xprop", *a], capture_output=True, text=True, timeout=20).stdout
def vensters(): return set(re.findall(r"0x[0-9a-f]+", x("-root", "_NET_CLIENT_LIST")))
def veld(f, k): m = re.search(r"^%s=(.*)" % re.escape(k), f, re.M); return m[1] if m else ""
L = {}
for d in ("/usr/share/applications", "/usr/local/share/applications", os.path.expanduser("~/.local/share/applications")):
    for p in glob.glob(d + "/*.desktop"):
        f = open(p, encoding="utf-8", errors="replace").read().split("\n[Desktop Action")[0]
        if veld(f, "Type") == "Application" and veld(f, "NoDisplay") != "true" and veld(f, "Hidden") != "true" and not re.search(r"(^|;)XFCE($|;)", veld(f, "NotShowIn")) and (not veld(f, "OnlyShowIn") or "XFCE" in veld(f, "OnlyShowIn")): L[os.path.basename(p)[:-8]] = veld(f, "Name")
        else: L.pop(os.path.basename(p)[:-8], None)   # our own copy in /usr/local hides it
NIET = {"anodizedos-install", "anodizedos-wissel", "xfce4-session-logout", "anodizedos-launchpad", "anodizedos-zoek"}   # erases a disk, changes the look, logs out, or has no window of its own
ids = sys.argv[1:] or ["thunar"] + sorted(k for k in L if k not in NIET and k != "thunar"); ref = None
for i in ids:
    if not os.environ.get("WARM"): subprocess.run("sudo -n sh -c 'sync; echo 3 > /proc/sys/vm/drop_caches' 2>/dev/null", shell=True)   # WARM=1: as the second time that somebody opens it
    voor = vensters(); t0 = time.time()
    nieuw = set()
    try: Gio.DesktopAppInfo.new(i + ".desktop").launch([], None)   # as the menu does it
    except (GLib.Error, TypeError) as e: print(f"   -         {i:42} DOES NOT START: {e}", flush=True); continue
    while time.time() - t0 < MAX and not nieuw: time.sleep(.15); nieuw = vensters() - voor
    s = time.time() - t0
    if not nieuw: print(f"   -         {i:42} NOTHING within {MAX} s", flush=True); continue
    time.sleep(1); w = sorted(nieuw)[0]; titel = (re.findall(r'"(.*)"', x("-id", w, "_NET_WM_NAME") or "") or ["?"])[0]; pids = {int(m) for v in vensters() - voor for m in re.findall(r"= (\d+)", x("-id", v, "_NET_WM_PID"))}
    namen = sorted({open(f"/proc/{q}/comm").read().strip() for q in pids if os.path.exists(f"/proc/{q}/comm")}); ref = ref or s
    print(f"{s:6.1f} s {s / ref:5.1f}x  {i:42} {titel[:46]:46} {' '.join(namen)}", flush=True)
    for q in pids:
        try: os.kill(q, 15)
        except OSError: pass
    for _ in range(40):
        if not vensters() - voor: break
        time.sleep(.25)
    else:
        for q in pids:
            try: os.kill(q, 9)
            except OSError: pass
print("KLIK-DONE")
