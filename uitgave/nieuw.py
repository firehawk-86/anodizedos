#!/usr/bin/python3 -I
"""nieuw.py [--kort N]: is there anything newer than what is in our newest approved image (build/goed-*/stand.tsv, made by stand.sh)?
Looks at kernel.org, Mozilla, ffmpeg.org, Debian Ports and Debian's security tracker; only downloads public lists, sends nothing about us.
Result on the screen and in ~/.local/state/anodizedos/nieuw.json: "snel" goes out by mail through the Huisbewaker on the owner's PC, "later" is counted in its weekly overview.
--lijst: also print every part that is newer at Debian.
--kort N: do nothing when the last good look is less than N hours ago."""
import functools, glob, json, lzma, os, re, subprocess, sys, time
HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); THUIS = os.path.expanduser("~"); C = THUIS + "/.cache/anodizedos-nieuw/"; S = THUIS + "/.local/state/anodizedos/nieuw.json"
# programs that read things from the internet, or guard the system: a hole in one of these that works from outside should not wait for the next round (one that needs somebody at the keyboard already can)
SNEL = set("""openssl gnutls28 openssh curl nghttp2 nghttp3 nss nspr ca-certificates network-manager wpa samba cifs-utils nfs-utils avahi cups cups-filters sudo policykit-1 systemd glibc dbus linux
 ffmpeg vlc mpv libvpx dav1d opus flac libvorbis libogg lame mpg123 libsndfile taglib libass libmatroska srt gst-plugins-base1.0 gst-plugins-good1.0 gst-plugins-bad1.0 gst-plugins-ugly1.0 freetype harfbuzz libwebp libpng1.6 libjpeg-turbo tiff librsvg gdk-pixbuf libavif libheif jpeg-xl openjpeg2 openexr libraw libopenraw mujs poppler djvulibre
 libxml2 expat zlib xz-utils bzip2 libzstd libarchive sqlite3 libssh libssh2 krb5 unzip json-glib claws-mail gapless strawberry thunar gvfs atril ristretto libreoffice python3.14 xorg-server lightdm bluez apt dpkg gnupg2 libgcrypt20""".split())
# only then a hole can wait; in doubt it is urgent (the tracker's own field "scope" says "local" for everything)
THUIS_NODIG = re.compile(r"\b[Ll]ocal(ly)?[- ](authenticated |unprivileged |logged)?(user|attacker|privilege|access|authenticated|admin)|physical(ly)? (access|proximate)|with a shell")
def lees():
    try: return json.load(open(S))
    except (OSError, ValueError): return {}
def haal(naam, url, oud_mag=False):   # only again when it changed
    f = C + naam; a = ["curl", "-sfL", "--compressed", "--proto", "=https", "--retry", "2", "-m", "60", "-R", "-o", f + ".deel"] + (["-z", f] if os.path.exists(f) else []) + [url]
    if subprocess.run(a).returncode: raise OSError("no answer from " + url.split("/")[2])
    if os.path.exists(f + ".deel"):
        if os.path.getsize(f + ".deel"): os.replace(f + ".deel", f)
        else: os.remove(f + ".deel")
    return f
# Debian's order of versions
def _orde(c): return -1 if c == "~" else 0 if c.isdigit() or not c else ord(c) if c.isalpha() else ord(c) + 256
def _deel(a, b):
    while a or b:
        x, y = re.match(r"\D*", a)[0], re.match(r"\D*", b)[0]
        for i in range(max(len(x), len(y))):
            v, w = _orde(x[i:i + 1]), _orde(y[i:i + 1])
            if v != w: return -1 if v < w else 1
        a, b = a[len(x):], b[len(y):]; x, y = re.match(r"\d*", a)[0], re.match(r"\d*", b)[0]
        if int(x or 0) != int(y or 0): return -1 if int(x or 0) < int(y or 0) else 1
        a, b = a[len(x):], b[len(y):]
    return 0
def ouder(a, b):   # a is older than b
    def delen(v): e, _, r = v.rpartition(":"); u, _, d = r.rpartition("-") if "-" in r else (r, "", "0"); return int(e or 0), u, d
    p, q = delen(a), delen(b); return (p[0] < q[0]) if p[0] != q[0] else (_deel(p[1], q[1]) or _deel(p[2], q[2])) < 0
def kaal(v): return re.sub(r"(\+b\d+)?(\+(poweros|anodizedos)\d*)?$", "", v, count=1)   # without our mark, a rebuild or both (0.46.4-1+b2+anodizedos1)
def getallen(v): return tuple(int(x) for x in re.findall(r"\d+", v))

def kernel(wij, snel, later):
    v = next(x for p, x, *_ in wij if p.startswith("linux-image-")).split("-")[0]; reeks = ".".join(v.split(".")[:2])
    R = json.load(open(haal("kernel.json", "https://www.kernel.org/releases.json"))); r = next((r for r in R["releases"] if re.fullmatch(re.escape(reeks) + r"(\.\d+)?", r["version"]) and r["moniker"] in ("stable", "longterm")), None)
    if not r or r["iseol"]: snel["kernel"] = f"Kernel: de reeks {reeks} krijgt geen reparaties meer, de nieuwste is {R['latest_stable']['version']} (wij hebben {v})"
    elif getallen(r["version"]) > getallen(v): snel["kernel"] = f"Kernel {r['version']} is uit (wij hebben {v})"
    return f"kernel {v}"
def anode(wij, snel, later):
    v = next(x for p, x, *_ in wij if p == "firefox").split("esr")[0]; F = json.load(open(haal("firefox.json", "https://product-details.mozilla.org/1.0/firefox_versions.json"))); n = F["FIREFOX_ESR"].replace("esr", "")
    if getallen(n) > getallen(v): snel["anode"] = f"Beveiliging: Firefox ESR {n} is uit, Anode heeft nog {v}"
    if F.get("FIREFOX_ESR_NEXT"): later["anode-reeks"] = f"Mozilla begint een nieuwe ESR-reeks ({F['FIREFOX_ESR_NEXT']}); Anode moet daar binnen enkele maanden naartoe"
    return f"Anode {v}"
def ffmpeg(wij, snel, later):   # the older series that Anode needs; the players use the same version as Debian
    v = re.search(r"ffmpeg-(\d+\.\d+(?:\.\d+)?)\.tar", open(HIER + "/src/ffmpeg8-firefox.sh").read())[1]; reeks = ".".join(v.split(".")[:2])
    n = max(re.findall(r"ffmpeg-(" + re.escape(reeks) + r"(?:\.\d+)?)\.tar\.xz\"", open(haal("ffmpeg.html", "https://ffmpeg.org/releases/")).read()), key=getallen)
    if getallen(n) > getallen(v): snel["ffmpeg-anode"] = f"FFmpeg {n} is uit; de video in Anode gebruikt nog {v}"
    return f"FFmpeg in Anode {v}"
def tailscale(wij, snel, later):   # optional, but it listens to the network: every release needs a build of our own
    import glob
    v = max((re.search(r"_([\d.]+)-", f)[1] for f in glob.glob(HIER + "/build/los/anodizedos-tailscale_*.deb")), key=getallen); n = json.load(open(haal("tailscale.json", "https://api.github.com/repos/tailscale/tailscale/releases/latest")))["tag_name"].lstrip("v")
    if getallen(n) > getallen(v): snel["tailscale"] = f"Tailscale {n} is uit, ons pakket heeft {v}"
    return f"Tailscale {v}"
def debian(wij, snel, later):
    nu, bron = {}, {}   # newest version of every package, and of the source it was built from
    for deel in ("sid", "unreleased"):
        for s in lzma.open(haal(f"Packages-{deel}.xz", f"https://deb.debian.org/debian-ports/dists/{deel}/main/binary-ppc64/Packages.xz"), "rt").read().split("\n\n"):
            f = dict(re.findall(r"^(Package|Version|Source): (.*)$", s, re.M))
            if not f: continue
            p, v = f["Package"], f["Version"]; m = re.match(r"(\S+)(?: \((.*)\))?", f.get("Source", p)); sv = m[2] or kaal(v)
            if p not in nu or ouder(nu[p], v): nu[p] = v; bron[p] = sv
    if len(nu) < 50000: raise ValueError("Debian's list is not complete")
    proef = []
    for p, v, s, sv, k in wij:   # what we built or copied ourselves has to follow by hand
        if k == "-" or p.startswith(("firefox", "linux-image", "anodizedos-")) or p not in nu or not ouder(kaal(v), kaal(nu[p])): continue
        # Xfce with an odd second number (4.21) is a preview of the next one: nothing to hurry for, it comes with the finished one (4.22)
        if (m := re.match(r"4\.(\d+)\.", kaal(nu[p]))) and int(m[1]) % 2 and v.startswith("4.") and re.match(r"xf|thunar|libxf|libthunar|exo|garcon|tumbler", s): proef.append(s); continue
        # a new build of the same source matters little; a new Mesa or FFmpeg needs our copy made again
        snel.setdefault("eigen-" + s, f"{s}: Debian heeft {kaal(nu[p])}, onze eigen bouw is {kaal(v)}")
    if proef: later["xfce"] = f"Debian heeft al een voorproefje van de volgende Xfce; onze eigen bouw van {', '.join(sorted(set(proef)))} wacht op de echte"
    anders = [p for p, v, *_ in wij if p in nu and ouder(v, nu[p]) and "poweros" not in v and "anodizedos" not in v]
    lek = json.load(open(haal("lekken.json", "https://security-tracker.debian.org/tracker/data/json")))
    if len(lek) < 2000: raise ValueError("the security list is not complete")
    van = {}; [van.setdefault(s, (kaal(sv), k)) for p, v, s, sv, k in wij if not p.startswith(("firefox", "linux-image", "anodizedos-"))]; licht = []; wacht = []
    for s, (sv, k) in sorted(van.items()):
        gaten = [c for c, x in lek.get(s, {}).items() if (r := x["releases"].get("sid")) and r["status"] == "resolved" and r.get("urgency") != "unimportant" and r.get("fixed_version", "0") != "0" and ouder(sv, r["fixed_version"])]
        if not gaten: continue
        # what can really be installed over ours: a library that got a new name (libjxl0.11 -> 0.13) reaches us only when the programs that use it are built again
        kan = [bron.get(p, "0") for p, v, t, *_ in wij if t == s]; best = min(kan, key=functools.cmp_to_key(lambda a, b: -1 if ouder(a, b) else 1 if ouder(b, a) else 0))
        gaten = [c for c in gaten if not ouder(best, lek[s][c]["releases"]["sid"]["fixed_version"])]
        if not gaten: wacht.append(s); continue
        if s in SNEL and not all(THUIS_NODIG.search(lek[s][c].get("description", "")) for c in gaten): snel["lek-" + s] = f"Beveiliging: {s} heeft een reparatie ({', '.join(gaten[:3])}{' en meer' if len(gaten) > 3 else ''}): {best}, wij hebben {sv}"
        else: licht.append(s)
    if licht: later["lekken"] = f"beveiligingsreparaties voor {len(licht)} minder dringende onderdelen: {', '.join(licht[:8])}{' en meer' if len(licht) > 8 else ''}"
    if wacht: later["wacht"] = f"reparaties die er wel zijn, maar via Debian nog niet voor onze programma's: {', '.join(wacht)}"
    if '--lijst' in sys.argv: [print(f'{p}\t{v}\t{nu[p]}') for p, v, *_ in wij if p in anders]
    if anders: later["anders"] = f"{len(anders)} van de {len(wij)} onderdelen zijn bij Debian intussen nieuwer"
    return f"Debian van {datum[6:8]}-{datum[4:6]}-{datum[:4]}"

oud = lees()
if "--kort" in sys.argv and time.time() - oud.get("goed", 0) < float(sys.argv[sys.argv.index("--kort") + 1]) * 3600: sys.exit(0)
os.makedirs(C, exist_ok=True); os.makedirs(os.path.dirname(S), exist_ok=True)
F = max(glob.glob(HIER + "/build/goed-*/stand.tsv"), key=lambda f: os.path.getmtime(os.path.dirname(f) + "/SHA256SUMS")); L = [l.rstrip("\n").split("\t") for l in open(F)]; datum = L[0][1]; wij = L[1:]
snel, later, regel, fout = {}, {}, [], {}
for f in (anode, kernel, ffmpeg, tailscale, debian):
    try: regel.append(f(wij, snel, later))
    except Exception as e:   # one source that does not answer must not hide the others: keep what was known of it
        fout[f.__name__] = f"{type(e).__name__}: {e}"[:200]; P = {"debian": ("eigen-", "lek-"), "anode": ("anode",), "kernel": ("kernel",), "ffmpeg": ("ffmpeg-",), "tailscale": ("tailscale",)}[f.__name__]; snel.update({k: v for k, v in oud.get("snel", {}).items() if k.startswith(P)})
snel = dict(sorted(snel.items(), key=lambda x: not x[1].startswith("Beveiliging")))
nu = {"tijd": time.time(), "goed": oud.get("goed", 0) if fout else time.time(), "image": os.path.basename(os.path.dirname(F)), "wij": ", ".join(regel), "snel": snel, "later": later, "fout": fout}
json.dump(nu, open(S + ".nieuw", "w"), ensure_ascii=False, indent=1); os.replace(S + ".nieuw", S)
print(f"{nu['image']}: {nu['wij']}\n\nNu doen:\n" + ("\n".join("- " + x for x in snel.values()) or "- niets") + "\n\nMag wachten:\n" + ("\n".join("- " + x for x in later.values()) or "- niets") + ("\n\nLukte niet:\n" + "\n".join(f"- {a}: {b}" for a, b in fout.items()) if fout else ""))
