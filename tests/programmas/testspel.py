# testspel.py DIR: two tiny console programs of our own (test.nes, test.gba) that draw a red, a green and a blue bar; shows if an emulator has its colours right on big-endian
import sys, struct
D = sys.argv[1]
h = bytes.fromhex
wait = h("2C022010FB"); addr = lambda a: h("A9%02X8D0620A9%02X8D0620" % (a >> 8, a & 255)); put = lambda v: h("A9%02X8D0720" % v)
fill = lambda t: h("A9%02XA2A0" % t) + h("8D07208D0720CAD0F7")          # 320 tiles = 10 rows
code = h("78D8A2FF9AE88E00208E0120") + wait + wait + addr(0x3F00) + put(0x0F) + put(0x16) + put(0x2A) + put(0x12) + addr(0x2000) + fill(1) + fill(2) + fill(3) + h("A900A2408D0720CAD0FA") + wait + h("A9008D05208D05208D0020A90A8D0120")
code += b"\x4C" + struct.pack("<H", 0xC000 + len(code))
prg = code.ljust(0x3FFA, b"\xEA") + struct.pack("<HHH", 0xC000, 0xC000, 0xC000)
tile = lambda c: (b"\xFF" if c & 1 else b"\0") * 8 + (b"\xFF" if c & 2 else b"\0") * 8
open(D + "/test.nes", "wb").write(b"NES\x1A\x01\x01\0\0" + bytes(8) + prg + b"".join(map(tile, range(4))).ljust(0x2000, b"\0"))
w = [0xE3A00301, 0xE3A01B01, 0xE3811003, 0xE1C010B0, 0xE3A02406]        # mode 3, picture memory
for c in (0xE3A0301F, 0xE3A03E3E, 0xE3A03C7C): w += [c, 0xE3A04C32, 0xE0C230B2, 0xE2544001, 0x1AFFFFFC]
r = bytearray(0xC0); r[0:4] = struct.pack("<I", 0xEA00002E); r[0xA0:0xA4] = b"TEST"; r[0xB2] = 0x96; r[0xBD] = (-(sum(r[0xA0:0xBD]) + 0x19)) & 255
open(D + "/test.gba", "wb").write(bytes(r) + b"".join(struct.pack("<I", x) for x in w + [0xEAFFFFFE]) + bytes(4096))
