#!/usr/bin/python3
"""vensterrand.py THEMES: the outline of light windows from hard grey (147) to soft steel; only the pictures of the xfwm4 part of WhiteSur-Light*. Plain Python, no picture library in the build container."""
import sys, glob, struct, zlib
def chunks(b):
    i = 8
    while i < len(b): n, t = struct.unpack(">I4s", b[i:i + 8]); yield t, b[i + 8:i + 8 + n]; i += 12 + n
def png(ch): return b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d)) for t, d in ch)
def pixels(w, h, depth, ctype, raw):
    n = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]; bpp = max(1, n * depth // 8); ln = (w * n * depth + 7) // 8; out = []; prev = bytes(ln); i = 0
    for _ in range(h):
        f, row = raw[i], bytearray(raw[i + 1:i + 1 + ln]); i += 1 + ln
        for x in range(ln):
            a = row[x - bpp] if x >= bpp else 0; b = prev[x]; c = prev[x - bpp] if x >= bpp else 0; p = a + b - c; q = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            row[x] = (row[x] + (0, a, b, (a + b) // 2, q)[f]) & 255
        out.append(bytes(row)); prev = row
    return out, n
total = 0
for f in glob.glob(sys.argv[1] + "/WhiteSur-Light*/xfwm4/*.png"):
    new = (201, 204, 209) if "inactive" in f else (176, 180, 187); ch = list(chunks(open(f, "rb").read())); w, h, depth, ctype, _, _, lace = struct.unpack(">IIBBBBB", ch[0][1]); rgb = lambda t: tuple(t) == (147, 147, 147); hit = 0
    if lace or depth == 16: print("skipped", f); continue
    rows, n = pixels(w, h, depth, ctype, zlib.decompress(b"".join(d for t, d in ch if t == b"IDAT"))); pal = next((d for t, d in ch if t == b"PLTE"), b""); tr = next((d for t, d in ch if t == b"tRNS"), b""); o = []
    for r in rows:
        line = bytearray([0])
        for x in range(w):
            if ctype == 3: k = r[x * depth // 8] >> (8 - depth - x * depth % 8) & (1 << depth) - 1; p = list(pal[3 * k:3 * k + 3]) + [tr[k] if k < len(tr) else 255]
            elif ctype in (0, 4):
                if depth < 8: k = r[x * depth // 8] >> (8 - depth - x * depth % 8) & (1 << depth) - 1; g, a = k * 255 // ((1 << depth) - 1), 0 if tr and struct.unpack(">H", tr)[0] == k else 255
                else: g = r[x * n]; a = r[x * n + 1] if n == 2 else 0 if tr and struct.unpack(">H", tr)[0] == g else 255
                p = [g, g, g, a]
            else: p = list(r[x * n:x * n + 3]) + [r[x * n + 3] if n == 4 else 0 if tr and struct.unpack(">HHH", tr) == tuple(r[x * n:x * n + 3]) else 255]
            if p[3] and rgb(p[:3]): p[:3] = new; hit += 1
            line += bytes(p)
        o.append(bytes(line))
    if hit: open(f, "wb").write(png([(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)), (b"IDAT", zlib.compress(b"".join(o), 9)), (b"IEND", b"")])); total += 1
print("window outline: softer in", total, "pictures")
