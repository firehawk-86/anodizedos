#!/usr/bin/env python3
"""maak.py LOGO.svg BOOTX...: put our own picture in the start file(s) that the Option screen of the Mac reads.
maak.py --neem BOOTX FILE...: take the picture that is in BOOTX and put it in FILE (needs nothing but Python; for the DVD, iso/mkiso.sh).

<OS-BADGE-ICONS> = "3434" (52 x 52, in hex) and three grids of 52 rows with one byte per dot: the picture, the picture while the button is
held down, and the mask (FF = draw, 00 = leave the button visible). The bytes are numbers in the 8-bit system palette of the old Mac OS
(00 = white, FF = black), not 3-3-2 colours: seen on a G5 (late 2005) on 2026-12-26. Our metal logo needs only the 16 greys of it.
Largest size that fits the button is 52 x 52. Needs rsvg-convert and Pillow. --kijk FILE.png shows what comes out."""
import io, re, subprocess, sys
N = 52
# the greys: from the 6x6x6 colour cube (steps of 33) and from the grey ramp (the steps in between)
GRIJS = {255: 0, 204: 43, 153: 86, 102: 129, 51: 172, 0: 255} | {v: 245 + i for i, v in enumerate((238, 221, 187, 170, 136, 119, 85, 68, 34, 17))}
def rooster(svg, kleiner=0, donkerder=1.0):
    from PIL import Image
    n = N - 2 * kleiner; G = 8
    im = Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(n * G), "-h", str(n * G), svg], capture_output=True, check=True).stdout)).convert("RGBA")
    # average only what is really drawn: no light or dark edge from the empty corners
    a = im.getchannel("A"); im = im.convert("RGBa").resize((n, n), Image.BOX).convert("RGBA"); a = a.resize((n, n), Image.BOX)
    beeld = [[0] * N for _ in range(N)]; masker = [[0] * N for _ in range(N)]
    for y in range(n):
        for x in range(n):
            if a.getpixel((x, y)) < 128: continue
            r, g, b, _ = im.getpixel((x, y)); l = (0.299 * r + 0.587 * g + 0.114 * b) * donkerder; v = min(GRIJS, key=lambda k: abs(k - l))
            beeld[y + kleiner][x + kleiner] = GRIJS[v]; masker[y + kleiner][x + kleiner] = 255
    return beeld, masker
def tekst(svg):
    b, m = rooster(svg); d, _ = rooster(svg, donkerder=0.6); h = lambda g: "\n".join("".join(f"{v:02X}" for v in r) for r in g)
    return f"<OS-BADGE-ICONS>\n{N:02X}{N:02X}\n{h(b)}\n\n{h(d)}\n\n{h(m)}\n</OS-BADGE-ICONS>"
def lees(t):
    """the other way round: the pictures out of a start file, as one PNG on the grey of the button"""
    from PIL import Image
    h = re.sub(r"\s", "", re.search(r"<OS-BADGE-ICONS>(.*?)</OS-BADGE-ICONS>", t, re.S)[1]); w, hh = int(h[:2], 16), int(h[2:4], 16); d = bytes.fromhex(h[4:]); assert len(d) == 3 * w * hh, len(d)
    naar = {i: v for v, i in GRIJS.items()}; uit = Image.new("L", (2 * w + 24, hh + 16), 178)
    for k in (0, 1):
        for i in range(w * hh):
            if d[2 * w * hh + i]: uit.putpixel((8 + k * (w + 8) + i % w, 8 + i // w), naar[d[k * w * hh + i]])
    return uit
if __name__ == "__main__":
    a = sys.argv[1:]; B = r"<OS-BADGE-ICONS>.*?</OS-BADGE-ICONS>"; neem = a and a[0] == "--neem" and a.pop(0); kijk = a.pop(a.index("--kijk") + 1) if "--kijk" in a else None; a = [x for x in a if x != "--kijk"]; blok = re.search(B, open(a[0]).read(), re.S)[0] if neem else tekst(a[0])
    for f in a[1:]:
        t = open(f).read(); nieuw, n = re.subn(B, lambda _: blok, t, flags=re.S); assert n == 1, f"{f}: {n} pictures"; open(f, "w").write(nieuw); print(f, len(nieuw), "bytes")
    if kijk: lees(blok).save(kijk)
