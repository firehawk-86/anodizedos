"""forumtekst.py: the text behind "Copy Summary" in About This Mac: what somebody else needs to know about this Mac, to paste on a forum or in a mail. In English, so that everybody can read it.
Only what is written out here goes in it: no serial number, name of the Mac or of a person, network address or disk. ANODIZEDOS_WORTEL is another folder than / (tests/forumtekst)."""
import glob, os, re, subprocess
W = os.environ.get("ANODIZEDOS_WORTEL", "")
def lees(f):
    try: return open(W + f, "rb").read().decode("utf-8", "replace").strip("\0\n ")
    except OSError: return ""
def doe(*c):
    try: return subprocess.run(c, capture_output=True, text=True, timeout=6, env={**os.environ, "LC_ALL": "C.UTF-8"}).stdout
    except (OSError, subprocess.TimeoutExpired): return ""
def versie(): return doe("dpkg-query", "-W", "-f", "${Version}", "anodizedos-system").strip() or (re.findall(r'^VERSION_ID="?([^"\n]*)', lees("/etc/os-release"), re.M) or ["?"])[0]
def gestart():
    if "boot=live" not in lees("/proc/cmdline").split(): return "disk"
    return "DVD" if re.search(r"^/dev/sr\d+ /run/live/medium ", lees("/proc/mounts"), re.M) else "USB stick"
def kaarten(regels):
    """the graphics cards in the output of lspci -nn, each with its number: names of cards are not always right"""
    uit = []
    for l in regels.splitlines():
        m = re.search(r"\[03(?:00|80|02)\]: (.*?) ?\[(\w{4}:\w{4})\]", l)
        if m: n = re.search(r"\[([^\]]+)\]$", m[1]); uit.append(f"{n[1] if n and n[1] != 'AMD/ATI' else m[1].split('] ')[-1]} ({m[2]})")
    return uit
def koeling():
    """hottest processor and the fans, from the fan control of the G5 (as weetje.sh); the G5s of 2003 and 2004 say cpu-diode-temp"""
    T = [float(w) for w in (lees(f[len(W):]) for n in ("temp", "diode-temp") for f in glob.glob(W + f"/sys/devices/platform/windfarm*/cpu-{n}*")) if re.fullmatch(r"\d+(\.\d+)?", w)]
    V = [int(w[:-4]) for w in (lees(f[len(W):]) for f in glob.glob(W + "/sys/devices/platform/windfarm*/*fan*")) if re.fullmatch(r"\d+ RPM", w)]; r = sorted((v + 5) // 10 * 10 for v in V)
    return f"{max(T):.0f} °C" if T else "not measured", (f"{len(r)}, {r[0]}" + (f" to {r[-1]}" if r[-1] != r[0] else "") + " rpm") if r else "not measured"
def stuur():
    """the driver of each graphics card: without 3D that is the first question"""
    return " + ".join(sorted({os.path.basename(os.path.realpath(x)) for x in glob.glob(W + "/sys/class/drm/card[0-9]*/device/driver") if "-" not in x.split("/")[-3]})) or "none"
def scherm(): return " + ".join(f"{b} on {a}" for a, b in re.findall(r"^(\S+) connected (?:primary )?(\d+x\d+)\+", doe("xrandr", "--current"), re.M)) or "unknown"
def geluid():   # the kernel calls the sound of the Mac itself SoundByLayout, or PMac with the name of the chip: say what it is. A name somebody can give to a device (the second line) stays out
    r = []
    for k, d in re.findall(r"^ *\d+ \[(\S+) *\]: *(\S+)", lees("/proc/asound/cards"), re.M):
        n = "built-in" if k == "SoundByLayout" or d == "SoundByLayout" or k.startswith("PMac") or d.startswith("PMac") else "USB device" if d == "USB-Audio" else k
        r.append(n) if n not in r else None
    return " + ".join(r) or "none found"
def netwerk():
    """only the state: the name of an interface can hold its address"""
    n = [d for d in glob.glob(W + "/sys/class/net/*") if os.path.exists(d + "/device")]; op = lambda l: any(lees(d[len(W):] + "/operstate") == "up" for d in l); wl = [d for d in n if os.path.isdir(d + "/wireless")]; dr = [d for d in n if d not in wl]
    return ("connected" if op(dr) else "not connected" if dr else "no port found"), ("connected" if op(wl) else "not connected" if wl else "card found, not in use" if "[0280]" in doe("lspci", "-nn") else "no card")
def kaartlog():
    """without 3D: what our own start of the graphics card wrote last (anodizedos-gpu), without the dates"""
    l = [x[20:] for x in lees("/var/lib/anodizedos/gpu.log").splitlines() if re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ", x)][-4:]
    return "Graphics log: " + "; ".join(l) + "\n" if l else ""
def mislukt():
    n = [l.split()[0] for l in doe("systemctl", "--failed", "--plain", "--no-legend").splitlines() if l.strip()]; s = [x[:-8] for x in n if x.endswith(".service") and "@" not in x]   # other units can have the name of a folder or a person in them
    return str(len(n)) + (f" ({', '.join(s[:4])})" if s else "")
def tekst(naam, processor, geheugen, drie_d):
    k = " + ".join(kaarten(doe("lspci", "-nn"))) or "unknown"; m = drie_d and re.search(r"(?:Dedicated video memory|Video memory): (\d+) ?MB", doe("glxinfo", "-B")); warm, fans = koeling()
    kabel, wifi = netwerk(); fw = next((m[1] for m in (re.search(r"(\d+\.\d+\.\w+) BootROM", lees(f[len(W):])) for f in glob.glob(W + "/proc/device-tree/rom@*/boot-rom@*/model")) if m), "")
    return f"""AnodizedOS {versie()}, kernel {os.uname().release}, started from: {gestart()}
Mac: {naam}, {lees("/proc/device-tree/model") or "unknown"}{f", Boot ROM {fw}" if fw else ""}
Processor: {processor} | Memory: {geheugen}
Graphics: {k}{f", {m[1]} MB" if m else ""} | 3D: {"on" if drie_d else "off"} | Driver: {stuur()}
Screen: {scherm()}
Sound: {geluid()} | Network cable: {kabel} | Wi-Fi: {wifi}
Temperature: {warm} | Fans: {fans}
Failed services: {mislukt()}
{"" if drie_d else kaartlog()}
What works: 
What doesn't: """
