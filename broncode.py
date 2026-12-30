#!/usr/bin/env python3
"""broncode.py SOURCES.txt FOLDER: fetch the complete Debian source of every package named in SOURCES.txt, so that it can stand next to the images (GPL-2, section 3: "from the same place").
Every file is checked: against Debian's own index of the frozen date (signature checked first), or, for a version that is not in it, against the hash of snapshot.debian.org and the .dsc. Files that are there already and right are kept. Packages of ours (*) get the Debian source they were made from; what does not come from Debian at all is in EIGEN."""
import concurrent.futures as cf, hashlib, json, lzma, os, re, subprocess, sys, time, urllib.parse, urllib.request
LIST, OUT = sys.argv[1:3]; DAG = re.search(r"debian-ports/(\d{8}T\d{6}Z)", open("overlay/etc/apt/sources.list.d/anodizedos.sources").read())[1]
SNAP = "https://snapshot.debian.org"; BASIS = f"{SNAP}/archive/debian/{DAG}"; EIGEN = ("firefox", "linux-upstream", "anodizedos-system", "anodizedos-look", "anodizedos-team")
def haal(u, n=5):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "source-fetch"}), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: raise
            time.sleep(5 * (i + 1))
        except OSError: time.sleep(5 * (i + 1))
    raise OSError("no answer: " + u)
def som(p, soort="sha256"):
    h = hashlib.new(soort)
    with open(p, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def index():
    d = OUT + "/.index"; os.makedirs(d, exist_ok=True); open(d + "/InRelease", "wb").write(haal(BASIS + "/dists/sid/InRelease"))
    r = subprocess.run(["podman", "run", "--rm", "-v", os.path.abspath(d) + ":/d:ro", "localhost/poweros-build", "sh", "-c", "for k in /usr/share/keyrings/debian-archive-keyring.*; do sqv --keyring $k --cleartext --output /tmp/o /d/InRelease >/dev/null 2>&1 && cat /tmp/o && exit 0; done; exit 1"], capture_output=True, text=True)
    if r.returncode or "SHA256:" not in r.stdout: sys.exit("the signature of Debian's index could not be checked")
    sha = dict((n, h) for h, n in re.findall(r"^ ([0-9a-f]{64})\s+\d+\s+(\S+)$", r.stdout, re.M)); idx = {}
    for c in ("main", "contrib", "non-free"):
        n = c + "/source/Sources.xz"; b = haal(f"{BASIS}/dists/sid/{n}")
        if hashlib.sha256(b).hexdigest() != sha[n]: sys.exit("index is not what Debian signed: " + n)
        for s in lzma.decompress(b).decode().split("\n\n"):
            f, k = {}, None
            for l in s.splitlines():
                if l[:1] == " ": f[k].append(l.strip())
                elif ":" in l: k, v = l.split(":", 1); f[k] = [v.strip()] if v.strip() else []
            if "Package" in f: idx[f["Package"][0], f["Version"][0]] = (f["Directory"][0], [x.split() for x in f.get("Checksums-Sha256", [])])
    return idx
def leg(p, urls, goed, soort):
    if os.path.exists(p) and som(p, soort) == goed: return 0
    for u in urls:
        try: b = haal(u)
        except OSError: continue
        if hashlib.new(soort, b).hexdigest() == goed: open(p + ".deel", "wb").write(b); os.rename(p + ".deel", p); return len(b)
    raise OSError("not found or wrong: " + p)
def pak(n, v):
    m = f"{OUT}/{n}_{v.replace(':', '%3a')}"; os.makedirs(m, exist_ok=True); t = 0
    if (n, v) in IDX:
        d, fs = IDX[n, v]
        for h, _, f in fs: t += leg(f"{m}/{f}", [f"https://deb.debian.org/debian/{d}/{f}", f"{BASIS}/{d}/{f}"], h, "sha256")
        return t, "index"
    j = json.loads(haal(f"{SNAP}/mr/package/{n}/{urllib.parse.quote(v)}/srcfiles?fileinfo=1"))
    for r in j["result"]:
        h = r["hash"]; f = j["fileinfo"][h][0]["name"]; t += leg(f"{m}/{f}", [f"{SNAP}/file/{h}"], h, "sha1")
    dsc = [f for f in os.listdir(m) if f.endswith(".dsc")]; s = open(f"{m}/{dsc[0]}").read().split("Checksums-Sha256:")[1]
    for h, _, f in re.findall(r"^ ([0-9a-f]{64}) (\d+) (\S+)$", s, re.M):
        if som(f"{m}/{f}") != h: raise OSError(f"{f} does not match its .dsc")
    return t, "snapshot"
IDX = index(); todo = []
for l in open(LIST).read().split("\n\n", 1)[1].splitlines():
    p = l.split()
    if p[0] not in EIGEN and not p[0].startswith("anodizedos-"): todo.append((p[0], re.sub(r"\+(poweros|anodizedos)\d+$", "", p[1])))
print(len(todo), "sources,", sum(k in IDX for k in todo), "in the signed index of", DAG, flush=True); fout, tot, t0 = [], 0, time.time()
with cf.ThreadPoolExecutor(6) as x:
    for i, (k, r) in enumerate(((futs[f], f) for futs in [{x.submit(pak, *k): k for k in todo}] for f in cf.as_completed(futs)), 1):
        try: tot += r.result()[0]
        except Exception as e: fout.append(k); print("!!", *k, e, flush=True)
        if i % 50 == 0: print(f"{i}/{len(todo)}  {tot / 1e9:.2f} GB  {time.time() - t0:.0f} s", flush=True)
print("done:", len(todo) - len(fout), "of", len(todo), f"{tot / 1e9:.2f} GB fetched, failed:", fout); sys.exit(bool(fout))
