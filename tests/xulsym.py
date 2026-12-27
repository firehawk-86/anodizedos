"""xulsym.py ADDRESSES UNSTRIPPED STRIPPED: names for the raw addresses of perf report (file offsets of the stripped file)"""
import sys, subprocess, bisect, collections, re
adr, X, Z = sys.argv[1:4]
seg = [(int(p[1],16), int(p[2],16), int(p[4],16)) for p in (l.split() for l in subprocess.run(["readelf","-lW",Z],capture_output=True,text=True).stdout.splitlines()) if p and p[0]=="LOAD"]
import struct
sec = {}
for l in subprocess.run(["readelf","-SW",X],capture_output=True,text=True).stdout.splitlines():
    m = re.match(r"\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)", l)
    if m: sec[m[1]] = tuple(int(m[k],16) for k in (2,3,4))
ov, oo, os_ = sec[".opd"]; f = open(X,"rb"); f.seek(oo); opd = f.read(os_)
if not any(opd[:8]):   # filled in by the loader: take the addends of the relocations
    rv, ro, rs = sec[".rela.dyn"]; f.seek(ro); r = f.read(rs); opd = bytearray(opd)
    for a, info, add in struct.iter_unpack(">QQq", r):
        if info & 0xffffffff == 22 and ov <= a < ov+os_: opd[a-ov:a-ov+8] = struct.pack(">q", add)
raw = {}
for l in subprocess.run(["readelf","-sW",X],capture_output=True,text=True).stdout.splitlines():
    q = l.split()
    if len(q) >= 8 and q[3] == "FUNC":
        v = int(q[1],16)
        if ov <= v < ov+os_: raw.setdefault(struct.unpack_from(">Q", opd, v-ov)[0], q[7])
names = subprocess.run(["c++filt"],input="\n".join(raw.values()),capture_output=True,text=True).stdout.split("\n"); syms = sorted(zip(raw, names)); print(len(syms), "functions")
A = [s[0] for s in syms]; t = collections.Counter(); n = 0
for l in open(adr):
    p = l.split(); c, a = int(p[0]), int(p[-1],16); n += c
    v = next((vv + a - o for o, vv, fs in seg if o <= a < o + fs), a); i = bisect.bisect(A, v) - 1; t[syms[i][1] if i >= 0 else "?"] += c
print(n, "samples")
for k, c in t.most_common(int(sys.argv[4]) if len(sys.argv) > 4 else 60): print("%5.1f%% %s" % (100*c/n, k[:150]))
g = collections.Counter()
for k, c in t.items():
    m = "garbage" if re.search(r"js::gc|GCMarker|Nursery|TenuringTracer|Sweep|Arena", k) else "css/style" if re.search(r"style::|selectors|Servo|geckoservo", k) else "display list" if re.search(r"DisplayList|nsDisplay|WebRenderCommand|Retained", k) else "layout" if re.search(r"Frame|Reflow|Layout|nsLine|nsText|gfxFont|Block", k) else "js engine" if re.search(r"^js::|JS::|jit::|JSObject|JSString|Js[A-Z]|JSAtom", k) else "dom" if re.search(r"dom::|nsINode|nsContent|Element|Mutation", k) else "other"; g[m] += c
print({k: "%.0f%%" % (100*c/n) for k, c in g.most_common()})
