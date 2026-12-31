#!/usr/bin/python3 -ISE
"""macschijf.py DEVICE: what is in the Mac part of a disc, as properties for udev (61-anodizedos-macschijf.rules); nothing when there is no such part.
The table has its entries at every 512 bytes; the numbers in them count in the block size that the first block names. (With entries at every 2048 bytes only,
the kernel does not find the part either, so such a disc stays without an icon.)
With more than one Mac part (Apple's own test discs) the largest; the kernel takes the first unless it is told the number."""
import os, subprocess, sys
with open(os.open(sys.argv[1], os.O_RDONLY | os.O_NONBLOCK), "rb", buffering=0) as f: b = f.read(65536)
n = int.from_bytes(b[2:4], "big") if b[:2] == b"ER" else 512
d = []
for i in range(1, len(b) // 512):
    e = b[i * 512:i * 512 + 80]
    if e[:2] != b"PM": break
    if e[48:80].split(b"\0")[0] in (b"Apple_HFS", b"Apple_HFSX"): d.append((int.from_bytes(e[12:16], "big"), -i, int.from_bytes(e[8:12], "big")))
if d:
    _, i, begin = max(d); r = subprocess.run(["/usr/sbin/blkid", "-p", "-o", "udev", "-O", str(begin * n), sys.argv[1]], capture_output=True, text=True).stdout
    t = [z[11:].strip('"') for z in r.splitlines() if z.startswith("ID_FS_TYPE=")]
    if t: print(r.strip())
    if t and t[0] in ("hfs", "hfsplus"): print(f"UDISKS_MOUNT_OPTIONS_{t[0].upper()}_DEFAULTS=ro" + (f",part={-i - 1}" if len(d) > 1 else ""))
