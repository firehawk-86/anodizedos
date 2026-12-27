#!/usr/bin/env python3
"""patch_swglkleur.py SRC: SWGL (Firefox's software drawing) takes single pixels apart as 32-bit numbers and assumes little-endian.
Seen as purple lines at the right edge of backgrounds made of a picture 1 pixel wide. Check: tests/rand.sh. After use: src/ff153-bewaar.sh"""
import sys
D=sys.argv[1]+'/gfx/wr/swgl/src/'
def ed(f,L):
    s=open(D+f).read()
    if 'SWGL_BIG_ENDIAN' in s: print(f,'already done'); return
    for a,b in L: assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    open(D+f,'w').write(s); print(f,'ok')
ed('texture.h',[
('SI vec4 pixel_to_vec4(uint32_t a, uint32_t b, uint32_t c, uint32_t d) {\n  U32 pixels = {a, b, c, d};\n','''// Pixels are bytes in memory (B, G, R, A). Read as one number their order
// depends on the machine.
#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
#  define SWGL_BIG_ENDIAN 1
#endif

SI vec4 pixel_to_vec4(uint32_t a, uint32_t b, uint32_t c, uint32_t d) {
  U32 pixels = {a, b, c, d};
#ifdef SWGL_BIG_ENDIAN
  return vec4(cast((pixels >> 8) & 0xFF), cast((pixels >> 16) & 0xFF),
              cast(pixels >> 24), cast(pixels & 0xFF)) *
         (1.0f / 255.0f);
#endif
'''),
('  U32 i = {(p >> 16) & 0xFF, (p >> 8) & 0xFF, p & 0xFF, p >> 24};\n','''#ifdef SWGL_BIG_ENDIAN
  U32 i = {(p >> 8) & 0xFF, (p >> 16) & 0xFF, p >> 24, p & 0xFF};
#else
  U32 i = {(p >> 16) & 0xFF, (p >> 8) & 0xFF, p & 0xFF, p >> 24};
#endif
'''),
('  Float g = CONVERT(pixels >> 8, Float) * (1.0f / 255.0f);\n  return vec4(r, g, 0.0f, 1.0f);','''  Float g = CONVERT(pixels >> 8, Float) * (1.0f / 255.0f);
#ifdef SWGL_BIG_ENDIAN
  return vec4(g, r, 0.0f, 1.0f);
#endif
  return vec4(r, g, 0.0f, 1.0f);'''),
('  Float g = cast(pixels >> 16) * (1.0f / 65535.0f);\n','''  Float g = cast(pixels >> 16) * (1.0f / 65535.0f);
#ifdef SWGL_BIG_ENDIAN
  return vec4(g, r, 0.0f, 1.0f);
#endif
'''),
('  Float b = CONVERT((pixels >> 8) & 0xFF, Float) * (1.0f / 255.0f);\n','''#ifdef SWGL_BIG_ENDIAN
  pixels = ((pixels & 0xFF) << 24) | ((pixels & 0xFF00) << 8) |
           ((pixels >> 8) & 0xFF00) | (pixels >> 24);
#endif
  Float b = CONVERT((pixels >> 8) & 0xFF, Float) * (1.0f / 255.0f);
'''),
('  return vec4_scalar{to_float(pixel & 0xFF), to_float(pixel >> 8), 0.0f, 1.0f};','''#ifdef SWGL_BIG_ENDIAN
  return vec4_scalar{to_float(pixel >> 8), to_float(pixel & 0xFF), 0.0f, 1.0f};
#endif
  return vec4_scalar{to_float(pixel & 0xFF), to_float(pixel >> 8), 0.0f, 1.0f};'''),
('  auto g = cast(rg >> 16) * (1.0f / 32767.0f);\n','''  auto g = cast(rg >> 16) * (1.0f / 32767.0f);
#ifdef SWGL_BIG_ENDIAN
  return vec4(g, r, 0.0f, 1.0f);
#endif
''')])
ed('gl.cc',[
('''    U32 rb = p & 0x00FF00FF;
    unaligned_store(dest, (p & 0xFF00FF00) | (rb << 16) | (rb >> 16));''','''#ifdef SWGL_BIG_ENDIAN
    U32 rb = p & 0xFF00FF00;
    unaligned_store(dest, (p & 0x00FF00FF) | (rb << 16) | (rb >> 16));
#else
    U32 rb = p & 0x00FF00FF;
    unaligned_store(dest, (p & 0xFF00FF00) | (rb << 16) | (rb >> 16));
#endif'''),
('''    uint32_t rb = p & 0x00FF00FF;
    *dest = (p & 0xFF00FF00) | (rb << 16) | (rb >> 16);''','''#ifdef SWGL_BIG_ENDIAN
    uint32_t rb = p & 0xFF00FF00;
    *dest = (p & 0x00FF00FF) | (rb << 16) | (rb >> 16);
#else
    uint32_t rb = p & 0x00FF00FF;
    *dest = (p & 0xFF00FF00) | (rb << 16) | (rb >> 16);
#endif'''),
('      color = bit_cast<uint32_t>(CONVERT(round_pixel(v), U8));\n','''      color = bit_cast<uint32_t>(CONVERT(round_pixel(v), U8));
#ifdef SWGL_BIG_ENDIAN
      color = __builtin_bswap32(color);  // from here on red is the lowest byte
#endif
'''),
('''      request_clear<uint32_t>(t,
                              (color & 0xFF00FF00) |
                                  ((color << 16) & 0xFF0000) |
                                  ((color >> 16) & 0xFF),
                              scissor);''','''      color = (color & 0xFF00FF00) | ((color << 16) & 0xFF0000) |
              ((color >> 16) & 0xFF);
#ifdef SWGL_BIG_ENDIAN
      color = __builtin_bswap32(color);
#endif
      request_clear<uint32_t>(t, color, scissor);'''),
('      request_clear<uint16_t>(t, uint16_t(color & 0xFFFF), scissor);','''#ifdef SWGL_BIG_ENDIAN
      color = __builtin_bswap16(uint16_t(color));
#endif
      request_clear<uint16_t>(t, uint16_t(color & 0xFFFF), scissor);''')])
