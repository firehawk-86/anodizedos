# functies.py PROFILE(uniq -c: n comm ip ...) LIB BASE(hex: address of file offset 0) [SEGMENT vaddr-offset]: samples per function (ELF v1: symbols point into .opd)
import sys, subprocess, struct, bisect, collections
prof, lib, base = sys.argv[1], sys.argv[2], int(sys.argv[3], 16)
sec = {}
for l in subprocess.run(["readelf", "-SW", lib], capture_output=True, text=True).stdout.split("\n"):
    p = l.replace("[ ", "[").split()
    if len(p) > 5 and p[0].startswith("[") and p[1].startswith("."): sec[p[1]] = (int(p[3], 16), int(p[4], 16), int(p[5], 16))
d = open(lib, "rb").read(); oa, oo, os_ = sec[".opd"]; F = {}
for l in subprocess.run(["readelf", "-sW", lib], capture_output=True, text=True).stdout.split("\n"):
    p = l.split()
    if len(p) >= 8 and p[3] == "FUNC" and p[6] != "UND":
        v = int(p[1], 16); n = int(p[2], 0)
        if oa <= v < oa + os_: v = struct.unpack(">Q", d[oo+v-oa:oo+v-oa+8])[0]
        F[v] = (p[7], n)
A = sorted(F); c = collections.defaultdict(collections.Counter); tot = collections.Counter()
for l in open(prof):
    p = l.split(None, 3); n = int(p[0]); t = p[1]; tot[t] += n
    if "libgallium" in p[3]:
        a = int(p[2], 16) - base; i = bisect.bisect(A, a) - 1; f = F[A[i]][0] if i >= 0 else "?"; c[t][f] += n
    else: c[t][p[3].strip()[-60:]] += n
for t in c:
    print("==", t, tot[t], "samples"); [print("  %5.1f%% %s" % (100*n/tot[t], f)) for f, n in c[t].most_common(int(sys.argv[4]) if len(sys.argv) > 4 else 45)]
