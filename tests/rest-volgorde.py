#!/usr/bin/python3 -I
"""rest-volgorde.py TRACE.gz INODES.gz [OUT]: from a recording of the start (kernel parameter trace_event=filemap:mm_filemap_add_to_page_cache) to the order in which the files are first read, and how much of each"""
import gzip, re, sys, collections
P = {}; S = {}
for l in gzip.open(sys.argv[2], "rt", errors="replace"):
    i, s, p = l.rstrip("\n").split(" ", 2); P.setdefault(int(i, 16) if 0 else int(i), p); S[int(i)] = int(s)
pages = collections.OrderedDict(); first = {}; back = set(); who = collections.defaultdict(collections.Counter); t7 = []
for l in gzip.open(sys.argv[1], "rt", errors="replace"):
    m = re.match(r"\s*(.+?)-\d+\s+\[\d+\]\s+\S+\s+([\d.]+): mm_filemap_add_to_page_cache: dev (\d+):(\d+) ino ([0-9a-f]+) pfn=\S+ ofs=(\d+)(?: order=(\d+))?", l)
    if not m: continue
    c, t, ma, mi, ino, ofs, o = m.groups(); c = c.replace(" ", "_"); t = float(t); ino = int(ino, 16); ofs = int(ofs) // 4096; n = 1 << int(o or 0)
    if (ma, mi) == ("7", "0"): f = pages.setdefault(ino, set()); f.update(range(ofs, ofs + n)); first.setdefault(ino, t); who[ino][c] += n
    elif (ma, mi) == ("8", "3"): back.update((ino, x) for x in range(ofs, ofs + n)); t7.append((t, len(back)))
print(f"{len(pages)} files, {sum(map(len, pages.values())) / 256:.0f} MB unpacked; {len(back) / 256:.0f} MB read from the stick", file=sys.stderr)
out = open(sys.argv[3], "w") if len(sys.argv) > 3 else None; meta = 0
for ino, f in pages.items():
    p = P.get(ino)
    if p is None: meta += len(f); continue
    if out: out.write(f"{first[ino]:.2f} {len(f)} {(S[ino] + 4095) // 4096} {who[ino].most_common(1)[0][0]} {p}\n")
print("without a name (tables of squashfs itself): %.1f MB" % (meta / 256), file=sys.stderr)
for lim in (10, 20, 30, 40, 50, 60, 80, 100, 150): print(f"at {lim} s: {max([n for t, n in t7 if t <= lim] or [0]) / 256:.0f} MB from the stick", file=sys.stderr)
