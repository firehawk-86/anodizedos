#!/usr/bin/env python3
"""pakket.py ROOT OUT VERSION DATE: make the three packages that hold AnodizedOS's own files, from a finished system (runs at the end of rootfs/customize.sh, needs dpkg-deb).
  anodizedos-look    icons, themes, wallpapers in one archive: large, changes rarely; gets a new version only when something in it changed (OUT/look.stand remembers)
  anodizedos-team    the pictures of the G5 family; also a new version only when one of them changed (OUT/team.stand)
  anodizedos-system  everything else, with the settings from /etc (see bijwerk-etc.py) and the kernel and programs it needs
Files over a Debian package's keep their diversion, now in the name of anodizedos-system. The live stick's own files are left out."""
import hashlib, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lijst import lijst, UITERLIJK, TEAM, MAAKSEL
R, OUT, V, DATUM = sys.argv[1:5]; H = os.path.dirname(os.path.abspath(__file__)); O = H + "/../overlay"; W = OUT + "/.werk"; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
eigen, om = lijst(R); over = sorted(p for p, s in eigen.items() if s == "over"); look = sorted(p for p in eigen if UITERLIJK.match(p[1:])); team = sorted(p for p in eigen if TEAM.match(p[1:]))
LIVE = re.compile(r"etc/(hostname$|hosts$|default/keyboard$|ssh/sshd_config\.d/|lightdm/lightdm\.conf\.d/90-live|sudoers\.d/live|polkit-1/rules\.d/90-live|xdg/autostart/anodizedos-welkom|systemd/system/anodizedos-(live|vooruit)|skel/\.cache/|apt/apt\.conf\.d/99mm|dpkg/dpkg\.cfg\.d/99mm|live/)")
etc = sorted(os.path.join(w, f)[len(O) + 1:] for w, _, fs in os.walk(O + "/etc") for f in fs) + ["etc/ld.so.conf.d/00-anodizedos-gl.conf", "etc/initramfs-tools/conf.d/anodizedos"]
etc = [p for p in etc if not LIVE.match(p) and os.path.lexists(f"{R}/{p}")]
def zet(t, p, naar=None):
    d = t + (naar or p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(R + p, d, follow_symlinks=False)
def pak(t, naam, versie, control, scripts):
    soort = control["arch"]; os.makedirs(t + "/DEBIAN", exist_ok=True); groot = sum(os.lstat(os.path.join(w, f)).st_size for w, _, fs in os.walk(t) for f in fs) // 1024
    open(t + "/DEBIAN/control", "w").write(f"Package: {naam}\nVersion: {versie}\nArchitecture: {control.pop('arch')}\nMaintainer: AnodizedOS <anodizedos@proton.me>\nBugs: https://github.com/firehawk-86/anodizedos/issues\nInstalled-Size: {groot}\nSection: admin\nPriority: optional\n" + "".join(f"{k}: {v}\n" for k, v in control.items() if v))
    for n, s in scripts.items(): open(f"{t}/DEBIAN/{n}", "w").write(s); os.chmod(f"{t}/DEBIAN/{n}", 0o755)
    subprocess.run(["find", t, "-type", "d", "-exec", "chmod", "755", "{}", "+"], check=True); f = f"{OUT}/{naam}_{versie}_{soort}.deb"
    subprocess.run(["dpkg-deb", "--root-owner-group", "-Zzstd", "-z12", "-b", t, f], check=True, stdout=subprocess.DEVNULL); print(f"{os.path.basename(f)}: {os.path.getsize(f) / 1e6:.1f} MB"); return f
# the look and the pictures of the team: the same content keeps the same version, so an update does not bring 60 MB for nothing
def zelfde(deel, wat, om_):
    """(sum of the content, version: the one from before when nothing changed)"""
    h = hashlib.sha256(om_)   # raise this text when something in the package around the files changes: same version must mean same package
    for p in wat:
        if not p.endswith("icon-theme.cache"): h.update(p.encode() + b"\0" + (os.readlink(R + p).encode() if os.path.islink(R + p) else open(R + p, "rb").read()) + b"\0")
    s = f"{OUT}/{deel}.stand"; oud = open(s).read().split() if os.path.exists(s) else ["", ""]; return h.hexdigest(), oud[1] if oud[0] == h.hexdigest() and os.path.exists(f"{OUT}/anodizedos-{deel}_{oud[1]}_all.deb") else V
h, lv = zelfde("look", look, b"maintainer anodizedos@proton.me")
if lv == V:
    # one archive inside the package instead of 59000 files: dpkg would need minutes for them on a G5, and read their names again at every later installation
    T = W + "/look"; D = T + "/usr/share/anodizedos"; os.makedirs(D); open(D + "/look.lst", "w").write("".join(p[1:] + "\n" for p in look))
    subprocess.run(["tar", "cf", D + "/look.tar", "-C", R, "--owner=0", "--group=0", "--numeric-owner", "--no-recursion", "-T", D + "/look.lst"], check=True)
    pak(T, "anodizedos-look", V, {"arch": "all", "Depends": "python3", "Description": "icons, themes and wallpapers of AnodizedOS"}, {"postinst": open(H + "/look-postinst").read()})
    open(OUT + "/look.stand", "w").write(h + " " + V + "\n")
else: print("anodizedos-look: unchanged, stays", lv)
h, tv = zelfde("team", team, b"1")
if team and tv == V:
    T = W + "/team"; [zet(T, p) for p in team]; pak(T, "anodizedos-team", V, {"arch": "all", "Description": "the G5 family of AnodizedOS: its figures and wallpapers\n One figure for every kind of Power Mac G5 and its graphics cards. To do without them: anodizedos-team uit, or Appearance."}, {}); open(OUT + "/team.stand", "w").write(h + " " + V + "\n")
elif team: print("anodizedos-team: unchanged, stays", tv)
# the system. Protected: whoever removes the look or the team gets a refusal from apt, not the question whether the system may go too
T = W + "/system"; apart = {*look, *team}; [zet(T, p) for p in eigen if p not in apart]; [zet(T, "/" + p, "/usr/share/anodizedos/" + p) for p in etc]; shutil.copy2(H + "/bijwerk-etc.py", T + "/usr/share/anodizedos/bijwerk-etc.py"); [shutil.copy2(H + "/" + n, T + "/usr/share/anodizedos/" + n) for n in ("etc-geschiedenis.tsv", "etc-15.list")]
open(T + "/usr/share/anodizedos/diensten", "w").write("".join(u + "\n" for u in ("anodizedos-gpu.service", "anodizedos-gpufan.service", "anodizedos-gpudruk.service", "anodizedos-gpu-ok.timer", "anodizedos-voorladen.service", "anodizedos-voorlezen.service", "anodizedos-updates.timer") if os.path.exists(f"{R}/etc/systemd/system/{u}")))
kern = sorted(re.findall(r"^Package: (linux-image-\S+-anodizedos\S*)$", open(R + "/var/lib/dpkg/status").read(), re.M))[-1:]
dep = kern + [f"anodizedos-look (>= {lv})"] + [f"anodizedos-team (>= {tv})"] * bool(team) + [l.strip() for l in open(H + "/nodig.list") if l.strip() and not l.startswith("#")]
pak(T, "anodizedos-system", V, {"arch": "ppc64", "Protected": "yes", "Depends": ", ".join(dep), "Description": f"AnodizedOS itself: its programs, settings and start-up\n Made for the Debian set of {DATUM}."},
    {"preinst": open(H + "/preinst").read().replace("@OVER@", " ".join(over)), "postinst": open(H + "/postinst").read(), "prerm": "#!/bin/sh\n[ \"$1\" != remove ] || { echo 'anodizedos-system is the system itself and cannot be removed' >&2; exit 1; }\n"})
shutil.rmtree(W); print(len(look), "look,", len(team), "team,", len(eigen) - len(look) - len(team), "system,", len(etc), "settings,", len(over), "over a Debian file")
