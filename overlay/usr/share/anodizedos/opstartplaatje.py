#!/usr/bin/env python3
"""opstartplaatje.py [PARTITION]: give the start partition of an installed system the newest picture for the Option screen of the Mac.

Up to version 22 that was the GNU head that GRUB brings. The start files (BootX and ofboot.b) are text with the picture inside, and the new
picture takes exactly as many bytes, so only those bytes are written over: no file system work, and GRUB itself is not touched. Anything
unexpected: nothing is written. Without PARTITION: number 2 of the disk with /, where the installer puts it."""
import os, re, subprocess, sys
def partitie():
    r = subprocess.run(["findmnt", "-nvo", "SOURCE", "/"], capture_output=True, text=True).stdout.strip(); s = "/sys/class/block/" + os.path.basename(os.path.realpath(r))
    if not os.path.exists(s + "/partition"): return None
    d = os.path.dirname(os.path.realpath(s))
    return next(("/dev/" + n for n in os.listdir(d) if os.path.exists(f"{d}/{n}/partition") and open(f"{d}/{n}/partition").read().strip() == "2"), None)
def main():
    p = sys.argv[1] if len(sys.argv) > 1 else partitie()
    if not p: return "no start partition found"
    P = re.compile(rb"<OS-BADGE-ICONS>[0-9A-F\s]*</OS-BADGE-ICONS>"); nieuw = P.search(open(os.path.dirname(os.path.realpath(__file__)) + "/boot/BootX", "rb").read())[0]
    with open(p, "rb") as f: t = f.read(16 << 20)
    # an HFS partition with our name, made by the installer: anything else is not ours to write on
    if t[1024:1026] != b"BD" or t[1024 + 36:1024 + 47] != b"\x0aAnodizedOS": return "not a start partition of AnodizedOS"
    oud = [m for m in P.finditer(t) if t.rfind(b"<CHRP-BOOT>", max(0, m.start() - 400), m.start()) >= 0 and m[0] != nieuw]
    if not oud: return None
    if any(len(m[0]) != len(nieuw) for m in oud): return "the picture has another size"
    f = os.open(p, os.O_RDWR | os.O_SYNC)
    try:
        for m in oud:
            a, e = m.start() & ~4095, (m.end() + 4095) & ~4095; os.pwrite(f, t[a:m.start()] + nieuw + t[m.end():e], a)
        os.fsync(f); goed = all(os.pread(f, len(nieuw), m.start()) == nieuw for m in oud)
    finally: os.close(f)
    print(f"AnodizedOS: new picture for the start screen of the Mac ({len(oud)}x)"); return None if goed else "written, but it reads back differently"
if __name__ == "__main__":
    try: fout = main()
    except Exception as e: fout = str(e)
    if fout: print("AnodizedOS: picture of the start screen not changed:", fout, file=sys.stderr)
