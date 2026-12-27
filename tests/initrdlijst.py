#!/usr/bin/env python3
"""initrdlijst.py INITRD [FILE]: names of all files in an initrd (cpio pieces one after another, plain, xz or gzip); with FILE only the md5 of that file inside, with --inhoud FILE... the text of those files"""
import sys, lzma, zlib, hashlib
def cpio(b, i=0):
    while b[i:i + 6] in (b'070701', b'070702'):
        size, n = int(b[i + 54:i + 62], 16), int(b[i + 94:i + 102], 16); name = b[i + 110:i + 109 + n].decode(errors='replace')
        i = (i + 110 + n + 3) // 4 * 4; d = b[i:i + size]; i = (i + size + 3) // 4 * 4
        if name == 'TRAILER!!!': return i
        if len(sys.argv) < 3: print(name)
        elif sys.argv[2] == '--inhoud':
            if name in sys.argv[3:]: print('==', name); print(d.decode(errors='replace'))
        elif name == sys.argv[2]: print(hashlib.md5(d).hexdigest())
    return i
b = open(sys.argv[1], 'rb').read(); i = 0
while i < len(b):
    if b[i] == 0: i += 1; continue
    if b[i:i + 6] in (b'070701', b'070702'): i = cpio(b, i); continue
    if b[i:i + 6] == b'\xfd7zXZ\0': d = lzma.LZMADecompressor(); cpio(d.decompress(b[i:])); i = len(b) - len(d.unused_data); continue
    if b[i:i + 2] == b'\x1f\x8b': d = zlib.decompressobj(31); cpio(d.decompress(b[i:])); i = len(b) - len(d.unused_data); continue
    sys.exit('unknown piece at %d: %r' % (i, b[i:i + 8]))
