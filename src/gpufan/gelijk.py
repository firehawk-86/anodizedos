#!/usr/bin/env python3
"""gelijk.py: does the C program give the fan chip exactly the same orders as the Python one? Both talk to the same imitated card: the four registers with an LM64 behind them, that really follows the I2C protocol."""
import ctypes, io, contextlib, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); M, A, EN, Y, C, D = 0x7e60, 0x7e64, 0x7e68, 0x7e6c, 1, 0x100
class Kaart:
    def __init__(s, geheugen, doof=0, vergeet=False):
        s.r = {M: 0x12340000, A: 0x55, EN: 0x77000000, Y: 0}; s.g = dict(geheugen); s.log = []; s.doof = doof; s.vergeet = vergeet; s.n = 0
        s.c = s.d = 1; s.uit = 1; s.st = "rust"; s.b = 0; s.k = 0; s.reg = 0
    def rd(s, r): return (D if s.d and s.uit else 0) | (C if s.c else 0) if r == Y else s.r[r]
    def wr(s, r, v):
        s.log.append((r, v)); s.r[r] = v
        if r != EN: return
        c, d = not v & C, not v & D
        if s.c and c and s.d and not d: s.st, s.k, s.b, s.uit = "adres", 0, 0, 1; s.n += 1          # start
        elif s.c and c and not s.d and d: s.st, s.uit = "rust", 1                                    # stop
        elif c and not s.c: s.op(d)
        elif s.c and not c: s.neer()
        s.c, s.d = c, d
    def op(s, d):
        if s.st in ("adres", "reg", "in") and s.k < 8: s.b = s.b << 1 | (1 if d else 0)
        s.k += 1
    def neer(s):
        if s.st == "rust" or s.k == 0: return
        if s.st == "lees":
            if s.k < 8: s.uit = s.w >> (7 - s.k) & 1
            else: s.uit = 1
            return
        if s.k == 8:
            goed = not (s.doof and s.n >= s.doof)
            if s.st == "adres": goed = goed and s.b >> 1 == 0x18
            elif s.st == "reg": s.reg = s.b
            elif goed and not (s.vergeet and s.reg == 0x5b): s.g[s.reg] = s.b
            s.uit = 0 if goed else 1; s.ok = goed
        elif s.k == 9:
            s.uit = 1; b, s.k, s.b = s.b, 0, 0
            if not s.ok: s.st = "rust"
            elif s.st == "adres": s.st = "lees" if b & 1 else "reg"; s.w = s.g.get(s.reg, 0); s.uit = s.w >> 7 & 1 if b & 1 else 1
            else: s.st = "in"
def py(k, arg):
    t = open(H + "/gpufan.py").read(); a = t.index("p = card()"); b = t.index("def line("); t = t[:a] + t[b:]; t = t.replace("time.sleep(0.00001)", "pass"); uit = io.StringIO(); r = 0
    sys.argv = ["x"] + arg
    with contextlib.redirect_stdout(uit):
        try: exec(compile(t, "gpufan.py", "exec"), {"rd": k.rd, "wr": k.wr})
        except SystemExit as e: r = e.code or 0
        except OSError: r = 1
    return r, uit.getvalue()
T = tempfile.mkdtemp(); so = T + "/f.so"; subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-shared", "-fPIC", "-DTEST", "-o", so, H + "/gpufan.c", "-lm"], check=True)
def cc(k, arg):
    l = ctypes.CDLL(so); F, G = ctypes.CFUNCTYPE(ctypes.c_uint32, ctypes.c_uint32), ctypes.CFUNCTYPE(None, ctypes.c_uint32, ctypes.c_uint32); f, g = F(k.rd), G(k.wr)
    ctypes.c_void_p.in_dll(l, "rd").value = ctypes.cast(f, ctypes.c_void_p).value; ctypes.c_void_p.in_dll(l, "wr").value = ctypes.cast(g, ctypes.c_void_p).value
    return l.regel(1 if arg else 0)
LM = {0xfe: 1, 0xff: 0x51, 0x4d: 0x17, 0x4a: 0x20, 0x46: 0x40, 0x47: 0x0c, 1: 38, 0x10: 0x60}; slecht = 0
for naam, geh, arg, kw in [("normal", LM, [], {}), ("other top value", {**LM, 0x4d: 0x2f}, [], {}), ("another chip", {**LM, 0xff: 0x49}, [], {}), ("no maker number", {**LM, 0xfe: 0}, [], {}), ("status", LM, ["status"], {}), ("forgets one line of the table", LM, [], {"vergeet": True})] + [("deaf from transfer %d" % n, LM, [], {"doof": n}) for n in range(1, 60)]:
    a, b = Kaart(geh, **kw), Kaart(geh, **kw); r1, _ = py(a, arg); r2 = cc(b, arg); goed = a.log == b.log and a.g == b.g and r1 == r2; slecht += not goed
    if not goed or not naam.startswith("deaf"): print("same " if goed else "DIFFERENT", naam, "- orders:", len(a.log), len(b.log), "result:", r1, r2, "table:", [a.g.get(0x50 + i) for i in range(16)] if naam == "normal" else "")
print("ALL SAME" if not slecht else "%d DIFFERENT" % slecht); sys.exit(bool(slecht))
