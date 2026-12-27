#!/usr/bin/env python3
"""hand.py SOCKET STEP...: use an emulator (started with QMP=SOCKET) as somebody at the machine: only mouse and keyboard, nothing inside the system.
Steps: 700,400 = click there (the emulated desktop is 1280x800; the start menu 1920x1200, give RES then)   2:700,400 = double click   700,400>800,500 = drag   @700,400 = only point   :text = type it   !ret !tab !esc !alt-f4 = keys   +3 = wait 3 s   =NAME = picture in tests/run/NAME.png
password = type the one of tests/testaccount (never shown)"""
import json, os, socket, subprocess, sys, time
R = os.path.dirname(os.path.abspath(__file__)) + "/"; W, H = map(int, os.environ.get("RES", "1280x800").split("x"))
os.chdir(R + "run"); s = socket.socket(socket.AF_UNIX); s.settimeout(20); s.connect(sys.argv[1]); f = s.makefile("rw")
def do(c, **a):
    f.write(json.dumps({"execute": c, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "error" in r: sys.exit("%s: %s" % (c, r["error"]["desc"]))
        if "return" in r: return r["return"]
f.readline(); do("qmp_capabilities")
def at(x, y): do("input-send-event", events=[{"type": "abs", "data": {"axis": n, "value": round(v * 32767 / (m - 1))}} for n, v, m in (("x", x, W), ("y", y, H))]); time.sleep(.25)
def button(d): do("input-send-event", events=[{"type": "btn", "data": {"down": d, "button": "left"}}]); time.sleep(.09)
def keys(*k): do("send-key", keys=[{"type": "qcode", "data": x} for x in k]); time.sleep(.16)
SIGN = {" ": ["spc"], "-": ["minus"], ".": ["dot"], ",": ["comma"], "/": ["slash"], "_": ["shift", "minus"], "!": ["shift", "1"], "@": ["shift", "2"], "#": ["shift", "3"], "$": ["shift", "4"], ":": ["shift", "semicolon"], ";": ["semicolon"], "|": ["shift", "backslash"], "=": ["equal"], "~": ["shift", "grave_accent"], "*": ["shift", "8"], "?": ["shift", "slash"]}   # for a US keyboard
def typ(t):
    for c in t:
        if c.isascii() and c.isalnum(): keys(*(["shift"] if c.isupper() else []), c.lower())
        elif c in SIGN: keys(*SIGN[c])
        else: sys.exit("no key for one character")
for a in sys.argv[2:]:
    if a[0] == ":": typ(a[1:])
    elif a == "password": typ(open(R + "testaccount").read().split(":")[1].strip())
    elif a[0] == "!": keys(*a[1:].split("-"))
    elif a[0] == "+": time.sleep(float(a[1:]))
    elif a[0] == "=":
        n = a[1:]; do("screendump", filename="/work/tests/run/%s.ppm" % n); time.sleep(.5); subprocess.run(["magick", n + ".ppm", n + ".png"], check=True); os.remove(n + ".ppm")
    elif a[0] == "@": at(*map(int, a[1:].split(",")))
    elif ">" in a:
        (x, y), (u, v) = [tuple(map(int, p.split(","))) for p in a.split(">")]; at(x, y); button(True)
        for i in range(1, 13): at(x + (u - x) * i // 12, y + (v - y) * i // 12)
        button(False)
    else:
        t, p = a.split(":") if ":" in a else ("1", a); at(*map(int, p.split(",")))
        for _ in range(int(t)): button(True); button(False)
