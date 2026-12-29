#!/usr/bin/python3
"""overnemen.py: test of src/doom3/doom3 on the PC without a window: taking over a bought game (discs, no update, BFG Edition, Steam) and a damaged, a cut-off and a refused download. Uses made-up files and a web server of its own."""
import http.server, io, os, re, shutil, sys, tarfile, tempfile, threading, hashlib
H = tempfile.mkdtemp(); [os.environ.pop(k, None) for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME")]; os.environ.update(HOME=H, LANG="en_US.UTF-8", LC_ALL="", LC_MESSAGES=""); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/doom3/doom3")).read().split("\nif not spel()")[0]
g = {}; exec(compile(src, "doom3", "exec"), g); zeg = lambda x, w="": None; nee = lambda: False; ok = 0
def maak(p, n=3 << 20): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(os.urandom(n))
def verwacht(wat, f, tekst):
    global ok
    try: f(); r = "done"
    except g["Stop"] as e: r = str(e)
    goed = tekst in r; ok += goed; print("ok  " if goed else "FAIL", wat, "->", r[:110])
D = H + "/schijven"; G = g["MAP"]
[maak(f"{D}/cd{1 + k // 2}/Setup/Data/base/PAK00{k}.PK4") for k in range(5)]; maak(D + "/leeg/readme.txt"); maak(D + "/bfg/base/_common.resources"); [maak(f"{D}/upd/base/pak00{k}.pk4") for k in range(5, 9)]; maak(D + "/upd/d3xp/pak000.pk4")
verwacht("empty folder", lambda: g["neem"](D + "/leeg", zeg, nee), "no game files"); verwacht("BFG", lambda: g["neem"](D + "/bfg", zeg, nee), "BFG")
verwacht("disc 1", lambda: g["neem"](D + "/cd1", zeg, nee), "pak002.pk4 is still missing"); verwacht("disc 2", lambda: g["neem"](D + "/cd2", zeg, nee), "pak004.pk4 is still missing"); verwacht("disc 3", lambda: g["neem"](D + "/cd3", zeg, nee), "update 1.3.1"); assert not os.path.exists(G + "/base")   # the demo would not start otherwise
os.makedirs(G + "/base")   # what the engine leaves behind
verwacht("stopped halfway", lambda: g["neem"](D + "/upd", zeg, lambda: True), ""); assert not [f for w, _, fs in os.walk(G) for f in fs if f.endswith(".nieuw")]
verwacht("update and expansion", lambda: g["neem"](D + "/upd", zeg, nee), "done"); assert g["spel"]() == [] and os.path.exists(G + "/d3xp/pak000.pk4") and os.path.getsize(G + "/base/pak000.pk4") == 3 << 20
# downloads: a small archive built like the real one
b = io.BytesIO(); t = tarfile.open(fileobj=b, mode="w:gz")
for n, d in (("./demo/demo00.pk4", os.urandom(2 << 20)), ("./License.txt", b"LICENCE"), ("./setup.sh", b"rm -rf /")): i = tarfile.TarInfo(n); i.size = len(d); t.addfile(i, io.BytesIO(d))
t.close(); goed = b"#!/bin/sh\n" * g["KOP"] + b.getvalue(); g.update(GROOT=len(goed), SOM=hashlib.sha256(goed).hexdigest()); stand = {"wat": goed, "breek": 0}
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if stand["wat"] is None: return s.send_error(404)
        m = re.match(r"bytes=(\d+)-", s.headers.get("Range") or ""); a = int(m[1]) if m else 0; d = stand["wat"][a:]; s.send_response(206 if m else 200); s.send_header("Content-Length", str(len(d))); s.end_headers()
        if stand["breek"]: stand["breek"] -= 1; d = d[:len(d) // 3]
        s.wfile.write(d)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start(); g["BRON"][:] = [f"http://127.0.0.1:{srv.server_port}/a", f"http://127.0.0.1:{srv.server_port}/b"]
stand["wat"] = None; verwacht("servers refuse", lambda: g["demo"](zeg, nee), "does not work right now")
stand["wat"] = goed[:-9] + b"x" * 9; verwacht("damaged file", lambda: g["demo"](zeg, nee), "not right and was thrown away"); assert not os.path.exists(G + "/demo/.download")
stand.update(wat=goed, breek=3); verwacht("connection lost three times", lambda: g["demo"](zeg, nee), "done"); assert sorted(os.listdir(G + "/demo")) == ["License.txt", "demo00.pk4"] and open(g["LIC"]).read() == "LICENCE"
# the size of the screen at the first start
X = "Screen 0: minimum 320 x 200, current 3200 x 1200, maximum 8192 x 8192\nDVI-0 disconnected (normal left inverted right)\nDVI-1 connected 1280x1024+1920+0 (normal) 376mm x 301mm\n   1280x1024 60.02*+\nDVI-2 connected%s 1920x1200+0+0 (normal) 495mm x 310mm\n   1920x1200 59.95*+\n"
def beeld(wat, uit, wil, kwal="2"):
    global ok
    g["subprocess"] = type("P", (), {"run": staticmethod(lambda *a, **k: type("R", (), {"stdout": uit})), "TimeoutExpired": TimeoutError}); r = g["scherm"](); d = dict(zip(r[1::3], r[2::3])); goed = [d[k] for k in ("r_mode", "r_customWidth", "r_customHeight", "r_fullscreen") if k in d] == wil and d.get("com_machineSpec") == kwal and set(r[::3]) <= {"+set"}; ok += goed; print("ok  " if goed else "FAIL", wat, "->", r)
beeld("two screens, one is primary", X % " primary", ["-1", "1920", "1200", "1"]); beeld("no primary screen", X % "", ["-1", "1280", "1024", "1"]); beeld("xrandr says nothing", "", [])
os.makedirs(H + "/.config/dhewm3/demo"); open(H + "/.config/dhewm3/demo/dhewm.cfg", "w").close(); beeld("other game has a choice already", X % " primary", ["-1", "1920", "1200", "1"])
os.makedirs(H + "/.config/dhewm3/base"); open(H + "/.config/dhewm3/base/dhewm.cfg", "w").close(); beeld("own choice stays", X % " primary", [], None)
g["os"].statvfs = lambda p: type("V", (), {"f_bavail": 1, "f_frsize": 4096}); verwacht("full disk", lambda: g["demo"](zeg, nee), "not enough room"); shutil.rmtree(H); print(ok, "of 16 good"); sys.exit(ok != 16)
