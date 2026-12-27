"""ytgaten.py DATA UNSTRIPPED STRIPPED [MS]: (needs localhost/poweros-perf) finds the stretches of a perf recording in which no film picture was put together, and says which threads and functions ran then"""
import sys, subprocess, re, collections, runpy, os, bisect
D, X, Z = sys.argv[1:4]; MS = float(sys.argv[4]) if len(sys.argv) > 4 else 120
W = os.path.expanduser("~/Work/poweros"); src = open(W + "/tests/xulsym.py").read(); src = src[:src.index("t = collections.Counter()")]
g = {}; argv = sys.argv; sys.argv = ["x", "/dev/null", X, Z]; exec(compile(src, "xulsym", "exec"), g); sys.argv = argv
def name(off):
    v = next((vv + off - o for o, vv, fs in g["seg"] if o <= off < o + fs), off); i = bisect.bisect(g["A"], v) - 1; return g["syms"][i][1][:90] if i >= 0 else "?"
out = subprocess.run(["podman", "run", "--rm", "-v", W + ":/work", "localhost/poweros-perf", "perf", "script", "-f", "-i", D.replace(W, "/work"), "-F", "comm,tid,cpu,time,ip,sym,dso", "--show-mmap-events"], capture_output=True, text=True, errors="replace").stdout
base = {}; rows = []
for l in out.splitlines():
    m = re.search(r"PERF_RECORD_MMAP2? (-?\d+)/(-?\d+): \[(0x[0-9a-f]+)\((0x[0-9a-f]+)\) @ (0x[0-9a-f]+|0) .*libxul\.so", l)
    if m: base.setdefault("m", []).append((int(m[3], 16), int(m[4], 16), int(m[5], 16))); continue
    m = re.match(r"\s*(.+?)\s+(\d+)\s+\[(\d+)\]\s+([\d.]+):\s+([0-9a-f]+)\s+(.*?)\s+\((.*)\)$", l)
    if not m: continue
    ip = int(m[5], 16); s = m[6]
    if "libxul" in m[7]:
        for a, n, o in base.get("m", []):
            if a <= ip < a + n: s = name(ip - a + o); break
    elif "[unknown]" in s: s = os.path.basename(m[7]).split()[0]
    rows.append((float(m[4]), m[1], int(m[3]), s))
print(len(rows), "samples,", len(base.get("m", [])), "maps of libxul"); t0 = rows[0][0]
V = [t for t, c, p, s in rows if s.startswith(("CompositeYUV", "void linear_row_yuv", "g5yuv"))]; gaps = [(a, b) for a, b in zip(V, V[1:]) if b - a > MS / 1000]
print("film pictures put together in", len(V), "samples; gaps over", MS, "ms:", [(round(a - t0, 2), round((b - a) * 1000)) for a, b in gaps]); T = sum(b - a for a, b in gaps)
def show(f, title):
    c = collections.Counter(); k = collections.Counter(); n = 0
    for t, co, p, s in rows:
        if f(t): n += 1; c[co] += 1; k[co, s] += 1
    print("==", title, n, "samples"); print("  ", ", ".join("%s %.0f%%" % (a, 100 * b / n) for a, b in c.most_common(12)))
    for co in ("Renderer", "WRRende~ckend#1", "Compositor", "WRScene~ilder#1", "Isolated Web Co", "firefox"): 
        z = [(b, a[1]) for a, b in k.items() if a[0] == co]; m = sum(b for b, _ in z)
        if m: print("  %s:" % co, "; ".join("%.0f%% %s" % (100 * b / m, a[:60]) for b, a in sorted(z, reverse=True)[:7]))
inside = lambda t: any(a < t < b for a, b in gaps)
if gaps: show(inside, "in the gaps (%.0f ms together)" % (T * 1000))
show(lambda t: not inside(t), "outside")
if gaps and len(sys.argv) > 5:   # fifth argument: how many of the longest gaps to show as a time line per processor
    for a, b in sorted(sorted(gaps, key=lambda g: g[0] - g[1])[:int(sys.argv[5])]):
        for cpu in (0, 1):
            r = []; 
            for t, co, p, s in rows:
                if p == cpu and a - .02 <= t <= b + .02:
                    k = co if co != "Renderer" else "**" + s.split("(")[0].replace("void ", "").replace("int ", "")[:26]
                    if r and r[-1][0].startswith("**") and k.startswith("**") : r[-1][2] = t; r[-1][3] += 1
                    elif r and r[-1][0] == k: r[-1][2] = t; r[-1][3] += 1
                    else: r.append([k, t, t, 1])
            print("cpu%d %.2f-%.2f: " % (cpu, a - t0, b - t0) + " ".join("%s:%d" % (k.replace("Isolated Web Co", "PAGE").replace("av:h264:", ""), n * 2) for k, x, y, n in r))

