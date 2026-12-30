"""The AirPort card of this Mac. Its chip needs a file of Broadcom that nobody may pass on; Debian's package fetches it, checks it and unpacks it. Used by First Steps and by the root helper anodizedos-pakket."""
import os
PCI, FW = os.environ.get("ANODIZEDOS_PCI", "/sys/bus/pci/devices"), "/usr/lib/firmware/"
# the same choice as Debian's script makes: old chips have a package of their own; a chip that is not here has no driver or was never tested
OUD, NIEUW = ("4301", "4325"), ("4306", "4307", "4311", "4312", "4315", "4318", "4319", "4320", "4321", "4322", "4324", "4328", "4329", "432b", "432c", "4331", "4350", "4353", "4357")
def kaart():
    """(package, driver) for the wireless card in this Mac, or None"""
    try: L = sorted(os.listdir(PCI))
    except OSError: return None
    for d in L:
        def r(n):
            with open(os.path.join(PCI, d, n)) as f: return f.read().strip()
        try:
            if r("vendor") != "0x14e4" or not r("class").startswith("0x0280"): continue
            i, v = r("device")[2:], int(r("revision"), 16)
        except (OSError, ValueError): continue
        if i in OUD or i in ("4306", "4320", "4324") and v != 3: return "firmware-b43legacy-installer", "b43legacy"
        if i in NIEUW: return "firmware-b43-installer", "b43"
def klaar(driver):
    try: return any(f.endswith(".fw") for f in os.listdir(FW + driver))
    except OSError: return False
