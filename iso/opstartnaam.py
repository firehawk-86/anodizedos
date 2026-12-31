#!/usr/bin/env python3
"""opstartnaam.py FONT OUT [TEXT] [SIZE]: the picture of our name for the Option screen of the Mac (.disk_label), 12 lines high as Apple's own, with soft edges.
Format: 01, width and height in two bytes each, then one byte per point out of the 256 colours of Open Firmware (white 0, black 255, greys as in util/render-label.c of GRUB)."""
import sys
from PIL import Image, ImageDraw, ImageFont
GRIJS = {255: 0, 0: 255, 0xda: 43, 0xb3: 86, 0x87: 129, 0x54: 172, **{v: 245 + i for i, v in enumerate([0xf3, 0xe7, 0xcd, 0xc0, 0xa5, 0x96, 0x77, 0x66, 0x3f, 0x27])}}
font, uit = sys.argv[1:3]; tekst = sys.argv[3] if len(sys.argv) > 3 else "AnodizedOS"; maat = float(sys.argv[4]) if len(sys.argv) > 4 else 10.5; H = 12
f = ImageFont.truetype(font, maat); l, t, r, b = f.getbbox(tekst, anchor="ls"); B = round(r - l) + 8
im = Image.new("L", (B, H), 255); ImageDraw.Draw(im).text((4 - l, 10), tekst, font=f, fill=0, anchor="ls")
punten = bytes(GRIJS[min(GRIJS, key=lambda g: abs(g - v))] for v in im.tobytes())
open(uit, "wb").write(bytes([1]) + B.to_bytes(2, "big") + H.to_bytes(2, "big") + punten); print(f"{B}x{H}")
