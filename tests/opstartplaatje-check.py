"""opstartplaatje-check.py IMAGE BOOTX: how many start files in the image have the picture of BOOTX; "GNU" when there is one with another picture."""
import mmap, re, sys
B = rb"<OS-BADGE-ICONS>[0-9A-F\s]*</OS-BADGE-ICONS>"; goed = re.search(B, open(sys.argv[2], "rb").read())[0]
with open(sys.argv[1], "rb") as f:
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); p = 0; n = 0
    while (p := m.find(b"<OS-BADGE-ICONS>", p)) >= 0:
        if m[p:p + len(goed)] == goed: n += 1
        elif re.match(B, m[p:p + 40000]): print("GNU"); sys.exit()
        p += 16
print(n)
