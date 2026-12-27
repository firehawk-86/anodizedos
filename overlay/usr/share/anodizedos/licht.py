"""licht.py: import this before gi. PyGObject loads all of asyncio (0.2 s on a G5) for programs with coroutines; ours have none, so they get two empty stand-ins.
Only when PyGObject is exactly the one this was tested with (gi.stand, written when the image is made); after an update everything goes the normal way."""
import os, sys, types
G = "/usr/lib/python3/dist-packages/gi/"
def stand(): return " ".join("%d-%d" % (s.st_size, s.st_mtime) for s in (os.stat(G + f) for f in ("_ossighelper.py", "events.py", "overrides/Gtk.py", "overrides/GLib.py", "overrides/Gio.py")))
def licht():
    try: ok = open(os.path.join(os.path.dirname(__file__), "gi.stand")).read().strip() == stand()
    except OSError: ok = False
    if not ok or "asyncio" in sys.modules or "gi" in sys.modules: return
    a = types.ModuleType("asyncio"); a.InvalidStateError = type("InvalidStateError", (Exception,), {}); a._get_running_loop = lambda: None; sys.modules["asyncio"] = a
    e = types.ModuleType("gi.events"); e.GLibEventLoop = type("GLibEventLoop", (), {}); e.GLibEventLoopPolicy = type("GLibEventLoopPolicy", (), {"_get_event_loop": staticmethod(lambda: None)}); sys.modules["gi.events"] = e
if __name__ == "__main__": print(stand())
else: licht()
