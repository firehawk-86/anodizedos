# patch_skia.py SRCDIR: make Skia in Firefox work on big-endian machines.
# Rule: a 32-bit pixel is BGRA in memory everywhere (what Gecko and the software renderer use), so on big-endian the word is 0xBBGGRRAA.
import sys, re
d = sys.argv[1] + '/gfx/skia/skia/'
def rd(f): return open(d + f).read()
def sub(f, a, b, n=1):
    s = rd(f); assert s.count(a) == n, (f, a[:60], s.count(a)); open(d + f, 'w').write(s.replace(a, b)); print('patched', f)
sub('include/config/SkUserConfig.h', '''// On all platforms we have this byte order
#define SK_A32_SHIFT 24
#define SK_R32_SHIFT 16
#define SK_G32_SHIFT 8
#define SK_B32_SHIFT 0
''', '''// On all platforms we have this byte order: B, G, R, A in memory
#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
#define SK_A32_SHIFT 0
#define SK_R32_SHIFT 8
#define SK_G32_SHIFT 16
#define SK_B32_SHIFT 24
#else
#define SK_A32_SHIFT 24
#define SK_R32_SHIFT 16
#define SK_G32_SHIFT 8
#define SK_B32_SHIFT 0
#endif
''')
f = 'include/core/SkTypes.h'; s = rd(f)
i = s.index('#if defined(SK_R32_SHIFT)\n'); e = '#define SK_G32_SHIFT 8\n#define SK_A32_SHIFT 24\n'; j = s.index(e) + len(e)
s = s[:i] + '#ifndef SK_CPU_BENDIAN\n' + s[i:j] + '#endif\n' + s[j:]; open(d + f, 'w').write(s); print('patched', f)
sub('src/core/SkColorPriv.h', '''#define SK_RGBA_R32_SHIFT   0
''', '''#ifdef SK_CPU_BENDIAN
#define SK_RGBA_R32_SHIFT   24
#define SK_RGBA_G32_SHIFT   16
#define SK_RGBA_B32_SHIFT   8
#define SK_RGBA_A32_SHIFT   0
#define SK_BGRA_B32_SHIFT   24
#define SK_BGRA_G32_SHIFT   16
#define SK_BGRA_R32_SHIFT   8
#define SK_BGRA_A32_SHIFT   0
#else
#define SK_RGBA_R32_SHIFT   0
'''); sub('src/core/SkColorPriv.h', '#define SK_BGRA_A32_SHIFT   24\n', '#define SK_BGRA_A32_SHIFT   24\n#endif\n')
s = rd('src/core/SkColorData.h'); i = s.index('/* Macro to covert between big endian'); j = s.index('#endif\n', i) + 7
open(d + 'src/core/SkColorData.h', 'w').write(s[:i] + '''/* Pixels keep their memory order, see SkUserConfig.h: nothing to convert. */
#define BE_CONVERT(c) (c)
''' + s[j:]); print('patched SkColorData.h')
sub('src/core/Sk4px.h', 'static_assert(SK_A32_SHIFT == 24,', 'static_assert(SK_A32_SHIFT == 24 || SK_A32_SHIFT == 0,')
sub('src/core/SkConvertPixels.cpp', 'dst[x] = src32[x] >> 24;', 'dst[x] = SkGetPackedA32(src32[x]);')
# raster pipeline: 8888 pixels are handled as little-endian words
f = 'src/opts/SkRasterPipeline_opts.h'
sub(f, 'SI void from_8888(U32 _8888, F* r, F* g, F* b, F* a) {\n', '''#ifdef SK_CPU_BENDIAN
SI U32 le_8888(U32 v) { return (v << 24) | ((v & 0xff00) << 8) | ((v >> 8) & 0xff00) | (v >> 24); }
#else
SI U32 le_8888(U32 v) { return v; }
#endif
SI void from_8888(U32 _8888, F* r, F* g, F* b, F* a) {
    _8888 = le_8888(_8888);
''')
s = rd(f)
i = s.index('HIGHP_STAGE(srcover_rgba_8888,'); j = s.index('\n}\n', i); k = s[i:j]; assert k.count('U32 dst = load<U32>(ptr);') == 1 and k.count('store(ptr, dst);') == 1
s = s[:i] + k.replace('U32 dst = load<U32>(ptr);', 'U32 dst = le_8888(load<U32>(ptr));').replace('store(ptr, dst);', 'store(ptr, le_8888(dst));') + s[j:]
i = s.index('HIGHP_STAGE(store_8888,'); j = s.index('\n}\n', i); k = s[i:j]; assert k.count('store(ptr, px);') == 1
s = s[:i] + k.replace('store(ptr, px);', 'store(ptr, le_8888(px));') + s[j:]; open(d + f, 'w').write(s); print('patched', f)
# portable swizzles
f = 'src/opts/SkSwizzler_opts.inc'; s = rd(f)
def fn(s, name):
    i = s.index('static void ' + name + '('); j = s.index('\n}\n', i); k = s[i:j]; o = k
    if 'const uint32_t* src' in k: k = re.sub(r'(?<![\w])src\[i\]', 'sk_le32(src[i])', k)
    k = re.sub(r'dst\[i\] = (.*?);', lambda m: 'dst[i] = sk_le32(' + m.group(1) + ');', k, flags=re.S); assert k != o, name
    return s[:i] + k + s[j:]
for n in 'RGBA_to_rgbA rgbA_to_RGBA rgbA_to_BGRA RGBA_to_bgrA RGBA_to_BGRA grayA_to_RGBA grayA_to_rgbA inverted_CMYK_to_RGB1 inverted_CMYK_to_BGR1 gray_to_RGB1 RGB_to_RGB1 RGB_to_BGR1'.split(): s = fn(s, n + '_portable')
a = 'static void RGBA_to_rgbA_portable('; s = s.replace(a, '''#ifdef SK_CPU_BENDIAN
SI uint32_t sk_le32(uint32_t v) { return __builtin_bswap32(v); }
#else
SI uint32_t sk_le32(uint32_t v) { return v; }
#endif

''' + a, 1); open(d + f, 'w').write(s); print('patched', f)
# image/imgFrame.cpp: the old workaround swapped the pixels after Skia had drawn an SVG picture; Skia now writes the right order itself
p = sys.argv[1] + '/image/imgFrame.cpp'; s = open(p).read(); i = s.index('#if MOZ_BIG_ENDIAN()\n  if (aBackend == gfx::BackendType::SKIA && canUseDataSurface) {'); j = s.index('#endif\n', i) + 7
open(p, 'w').write(s[:i] + s[j+1:]); print('patched imgFrame.cpp')
# constant colour fills: the pixel is written at the start of a uint64_t but used as a number, so on big-endian it must move to the low bits
f = '/gfx/skia/skia/src/core/SkRasterPipelineBlitter.cpp'; p = sys.argv[1] + f; s = open(p).read()
a = '        p.run(0,0,1,1);\n\n        switch (blitter->fDst.shiftPerPixel()) {'; assert s.count(a) == 1
open(p, 'w').write(s.replace(a, '''        p.run(0,0,1,1);
#ifdef SK_CPU_BENDIAN
        blitter->fMemsetColor >>= 64 - 8 * dst.info().bytesPerPixel();
#endif

        switch (blitter->fDst.shiftPerPixel()) {''')); print('patched SkRasterPipelineBlitter.cpp')

# gfx/thebes/gfxColor.h: icons (ICO) and BMP build their pixels as 32-bit words
p=sys.argv[1]+'/gfx/thebes/gfxColor.h'; s=open(p).read(); n=s.count('mozilla::gfx::SurfaceFormatBit::OS_'); assert n==8,n
s=s.replace('mozilla::gfx::SurfaceFormatBit::OS_','GFX_PACK_')
i=s.index('/**',s.index('#include')); 
s=s[:i]+'''// Pixels are B, G, R, A in memory on every machine (OS_RGBA), so the shifts in a 32-bit word depend on the byte order.
#if MOZ_BIG_ENDIAN()
#  define GFX_PACK_A 0
#  define GFX_PACK_R 8
#  define GFX_PACK_G 16
#  define GFX_PACK_B 24
#else
#  define GFX_PACK_A 24
#  define GFX_PACK_R 16
#  define GFX_PACK_G 8
#  define GFX_PACK_B 0
#endif

'''+s[i:]; open(p,'w').write(s); print('patched gfxColor.h')
