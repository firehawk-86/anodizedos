"""videobios.py: what the window and the root helper for the BIOS file of an ATI X1000 card both need to know."""
import glob, os
NAMES = {"R520": "Radeon X1800", "R580": "Radeon X1900", "RV570": "Radeon X1950 Pro", "RV560": "Radeon X1650 XT", "RV530": "Radeon X1600", "RV515": "Radeon X1300"}
CHIPS = {d: l.split()[0] for l in open("/usr/share/anodizedos/radeon-x1000") if not l.startswith("#") for d in l.split()[1:]}
FW = "/usr/lib/firmware/radeon/"; FREE = "/usr/share/anodizedos/videobios-vrij/radeon/"
def cards():
    """every graphics card in this Mac, vendor and device in one word: 100268b8"""
    rd = lambda p, n: open(p + "/" + n).read().strip()[2:]
    return [rd(p, "vendor") + rd(p, "device") for p in sorted(glob.glob("/sys/bus/pci/devices/*")) if rd(p, "class").startswith("03")]
def card():
    """(vendor, device) of the first graphics card, as four hexadecimal digits"""
    rd = lambda p, n: open(p + "/" + n).read().strip()[2:]
    for p in sorted(glob.glob("/sys/bus/pci/devices/*")):
        if rd(p, "class").startswith("03"): return rd(p, "vendor"), rd(p, "device")
    return "", ""
def problem(b, dev):
    """None when file b can be used for card dev, otherwise one of: nobios, broken, other"""
    w = lambda i: int.from_bytes(b[i:i + 2], "little")
    if not 0x4000 <= len(b) <= 0x40000 or b[:2] != b"\x55\xaa": return "nobios"
    p, h = w(0x18), w(0x48); n = b[2] * 512
    if b[p:p + 4] != b"PCIR" or w(p + 4) != 0x1002 or b[h + 4:h + 8] != b"ATOM": return "nobios"
    if n > len(b) or sum(b[:n]) % 256: return "broken"
    return None if CHIPS.get("%04x" % w(p + 6), "?") == CHIPS.get(dev) else "other"
def own(dev): return any(os.path.exists(FW + n) for n in ("vbios-1002-%s.bin" % dev, "vbios.bin"))   # chosen by the owner
def free(dev): return os.path.exists(FREE + "vbios-1002-%s.bin" % dev)   # our own (src/vrijbios), used when there is no other
def present(dev): return own(dev) or free(dev)
