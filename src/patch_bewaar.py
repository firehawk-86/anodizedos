# patch_bewaar.py SRCDIR: saving pictures on big-endian. Our pixels are B,G,R,A in memory everywhere (see patch_skia.py), but the encoders for PNG, JPEG, BMP
# and WebP read each pixel as a native word. That gave wrong colours in every picture Firefox makes itself: small site icons in the address bar, canvas.toDataURL, screenshots.
import re,sys
d = sys.argv[1] + '/image/encoders/'
for f, n in (('png/nsPNGEncoder.cpp', 1), ('jpeg/nsJPEGEncoder.cpp', 1), ('bmp/nsBMPEncoder.cpp', 2), ('webp/nsWebPEncoder.cpp', 1)):
    s = open(d + f).read()
    if 'readUint32(' in s and 'const uint32_t& pixelIn' not in s: print('already', f); continue
    s, a = re.subn(r'const uint32_t& pixelIn = \(\(const uint32_t\*\)\(aSrc\)\)\[x\];', 'const uint32_t pixelIn = mozilla::LittleEndian::readUint32(aSrc + x * 4);', s)
    s, b = re.subn(r'const uint32_t& pixelIn =\s*\(\(const uint32_t\*\)\(aData\)\)\[y \* aStride / 4 \+ x\];', 'const uint32_t pixelIn =\n            mozilla::LittleEndian::readUint32(aData + y * aStride + x * 4);', s)
    assert a + b == n, (f, a, b)
    if 'mozilla/EndianUtils.h' not in s: s = s.replace('#include "mozilla/CheckedInt.h"\n', '#include "mozilla/CheckedInt.h"\n#include "mozilla/EndianUtils.h"\n', 1)
    assert 'mozilla/EndianUtils.h' in s, f
    open(d + f, 'w').write(s); print('patched', f)
