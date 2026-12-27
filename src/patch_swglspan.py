# patch_swglspan.py SRCDIR: faster rows in SWGL for the G5 (g5span.h): stores without a detour over the stack, "over", solid colours and clearing with AltiVec; shadows and round corners only work out the pixels at their edges
import sys
R = sys.argv[1] + '/gfx/wr/'
def ed(f, *pairs):
    s = open(R + f).read()
    for a, b in pairs:
        if b in s: print('already', f); continue
        assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(R + f, 'w').write(s)
ed('swgl/src/vector_type.h',
 ('#    include "g5yuv.h"\n', '#    include "g5yuv.h"\n#    include "g5span.h"\n'),
 ('''SI void unaligned_store(P* p, T v) {
''', '''SI void unaligned_store(P* p, T v) {
#if defined(USE_G5YUV) && !defined(USE_VSX) && defined(__clang__)
  // A pixel row: see g5span.h. Only for types that live in a vector register.
  if constexpr (sizeof(P) == 4 && (std::is_same_v<T, VectorType<uint8_t, 16>> ||
                                   std::is_same_v<T, VectorType<uint16_t, 8>> ||
                                   std::is_same_v<T, VectorType<uint32_t, 4>>)) {
    g5_store((void*)p, (g5s_u8)v);
    return;
  }
#endif
'''))
ed('swgl/src/gl.cc', ('''                       : "memory", "cc");
}
#endif

static inline uint32_t clear_chunk(uint8_t value) {''', '''                       : "memory", "cc");
}
#elif defined(USE_G5YUV)
template <>
inline void fill_n<uint32_t>(uint32_t* dst, size_t n, uint32_t val) {
  g5_fill32(dst, n, val);
}
#endif

static inline uint32_t clear_chunk(uint8_t value) {'''))
ed('swgl/src/blend.h', ('''static void commit_solid_span(uint32_t* buf, WideRGBA8 r, int len) {
''', '''static void commit_solid_span(uint32_t* buf, WideRGBA8 r, int len) {
#ifdef USE_G5YUV
  if (blend_key == BLEND_KEY(GL_ONE, GL_ONE_MINUS_SRC_ALPHA)) {
    g5_over_solid(buf, (g5s_u8)pack(r), len);
    return;
  }
  // A mask of 1 changes nothing.
  if (blend_key == BLEND_KEY(GL_ZERO, GL_SRC_COLOR) &&
      vec_all_eq((g5s_u8)pack(r), (g5s_u8)vec_splat_s8(-1))) {
    return;
  }
#endif
'''))
ed('swgl/src/swgl_ext.h', ('''  int n = max(min(maxX + 1, endX) - curX, 0);
  // Try to process as many chunks as possible with full loads and stores.
  for (int end = curX + (n & ~3); curX < end; curX += 4, buf += 4) {
    auto src = applyColor(unaligned_load<packed_type>(&row[curX]), color);
''', '''  int n = max(min(maxX + 1, endX) - curX, 0);
#ifdef USE_G5YUV
  if constexpr (BLEND && std::is_same_v<P, uint32_t> &&
                std::is_same_v<C, NoColor>) {
    if (blend_key == BLEND_KEY(GL_ONE, GL_ONE_MINUS_SRC_ALPHA)) {
      g5_over_span(buf, &row[curX], n);
      buf += n;
      curX += n;
      n = 0;
    }
  }
#endif
  // Try to process as many chunks as possible with full loads and stores.
  for (int end = curX + (n & ~3); curX < end; curX += 4, buf += 4) {
    auto src = applyColor(unaligned_load<packed_type>(&row[curX]), color);
'''))
ed('webrender/res/ps_quad_mask.glsl', ('''vec4 pattern_fragment(vec4 _base_color) {
    vec2 clip_local_pos = vClipLocalPos.xy / vClipLocalPos.w;
''', '''#if defined(SWGL_DRAW_SPAN) && defined(WR_FEATURE_FAST_PATH)
// PowerOS: in a row through the rounded rectangle everything between the
// corners has the same mask. Only the pixels at both ends are worked out one by
// one; other kinds of rows are left to the fragment shader below.
float mask_at(vec2 pos, float aa_range) {
    float alpha = distance_aa(aa_range, sd_round_box(pos, v_clip_size, v_clip_radii));
    return mix(alpha, 1.0 - alpha, vClipMode.x);
}

void swgl_drawSpanRGBA8() {
    vec4 pos_step = swgl_interpStep(vClipLocalPos);
    if (pos_step.w != 0.0 || pos_step.y != 0.0 || pos_step.x <= 0.0 ||
        swgl_forceScalar(vClipLocalPos.w) != 1.0) {
        return;
    }
    vec2 pos = vClipLocalPos.xy;
    vec2 pos0 = swgl_forceScalar(pos);
    float aa_range = swgl_forceScalar(compute_aa_range(pos));
    // Half of this is where the anti-aliasing ends; the rest is for safety.
    float margin = recip(aa_range);
    float y = abs(pos0.y);
    if (y > v_clip_size.y - margin) {
        return;
    }
    float inner = v_clip_size.x - margin;
    float radius = max(max(v_clip_radii.x, v_clip_radii.y), max(v_clip_radii.z, v_clip_radii.w));
    if (y > v_clip_size.y - radius - margin) {
        inner = min(inner, v_clip_size.x - radius - margin);
    }
    float inv_step = recip(pos_step.x);
    float limit = float(swgl_SpanLength / swgl_StepSize);
    int start = int(clamp(ceil((-inner - pos0.x) * inv_step), 0.0, limit));
    int end = int(clamp(floor((inner - pos0.x) * inv_step), 0.0, limit));
    if (end <= start) {
        return;
    }
    int start_len = swgl_SpanLength - start * swgl_StepSize;
    while (swgl_SpanLength > start_len) {
        swgl_commitColorRGBA8(vec4(mask_at(pos, aa_range)));
        pos.x += pos_step.x;
    }
    swgl_commitPartialSolidRGBA8((end - start) * swgl_StepSize, vec4(1.0 - vClipMode.x));
    pos.x += pos_step.x * float(end - start);
    while (swgl_SpanLength > 0) {
        swgl_commitColorRGBA8(vec4(mask_at(pos, aa_range)));
        pos.x += pos_step.x;
    }
}
#endif

vec4 pattern_fragment(vec4 _base_color) {
    vec2 clip_local_pos = vClipLocalPos.xy / vClipLocalPos.w;
'''))
ed('webrender/res/ps_quad_box_shadow.glsl', ('''vec4 pattern_fragment(vec4 base_color) {
    vec2 shadow_pos = v_shadow_pos_local_pos.xy;
    vec2 local_pos  = v_shadow_pos_local_pos.zw;
''', '''vec4 shadow_at(vec4 shadow_pos_local_pos, vec4 base_color) {
    vec2 shadow_pos = shadow_pos_local_pos.xy;
    vec2 local_pos  = shadow_pos_local_pos.zw;
'''), ('''    return base_color * alpha * element_clip;
}
''', '''    return base_color * alpha * element_clip;
}

vec4 pattern_fragment(vec4 base_color) {
    return shadow_at(v_shadow_pos_local_pos, base_color);
}

#ifdef SWGL_DRAW_SPAN
// PowerOS: in a row between the corners of the element the shadow has one
// colour, and under the element itself there is none at all. Work out only the
// pixels at both ends one by one; rows that run through the anti-aliased top or
// bottom edge are left to the fragment shader.
void swgl_drawSpanRGBA8() {
    vec4 pos_step = swgl_interpStep(v_shadow_pos_local_pos);
    if (v_flags_is_mask != 0 || pos_step.y != 0.0 || pos_step.w != 0.0 ||
        pos_step.z <= 0.0 || pos_step.x != pos_step.z) {
        return;
    }
    vec4 pos = v_shadow_pos_local_pos;
    vec4 pos0 = swgl_forceScalar(pos);
    float margin = recip(swgl_forceScalar(compute_aa_range(pos.zw)));
    float inset = v_uv_scale_inset.z;
    float top = min(vElemCenter_Radius_TL.y - vElemCenter_Radius_TL.w,
                    vElemCenter_Radius_TR.y - vElemCenter_Radius_TR.w);
    float bottom = max(vElemCenter_Radius_BL.y + vElemCenter_Radius_BL.w,
                       vElemCenter_Radius_BR.y + vElemCenter_Radius_BR.w);
    bool inside = pos0.w >= top + margin && pos0.w <= bottom - margin;
    bool outside = pos0.w <= top - margin || pos0.w >= bottom + margin;
    if (!inside && !outside) {
        return;
    }
    float x0 = max(vElemCenter_Radius_TL.x, vElemCenter_Radius_BL.x) + margin;
    float x1 = min(vElemCenter_Radius_TR.x, vElemCenter_Radius_BR.x) - margin;
    bool empty = inside ? inset == 0.0 : inset == 1.0;
    if (!empty) {
        // The part where the middle of the blurred corner picture is stretched.
        float to_local = pos0.z - pos0.x;
        float alloc = recip(v_uv_scale_inset.x);
        x0 = max(x0, v_edge.x * alloc + to_local + margin);
        x1 = min(x1, v_edge.z * alloc + to_local - margin);
    }
    float inv_step = recip(pos_step.z);
    float limit = float(swgl_SpanLength / swgl_StepSize);
    int start = int(clamp(ceil((x0 - pos0.z) * inv_step), 0.0, limit));
    int end = int(clamp(floor((x1 - pos0.z) * inv_step), 0.0, limit));
    if (end <= start) {
        return;
    }
    int start_len = swgl_SpanLength - start * swgl_StepSize;
    while (swgl_SpanLength > start_len) {
        swgl_commitColorRGBA8(shadow_at(pos, v_color));
        pos.xz += pos_step.xz;
    }
    vec4 middle = vec4(0.0);
    if (!empty) {
        middle = swgl_forceScalar(shadow_at(pos, v_color));
    }
    swgl_commitPartialSolidRGBA8((end - start) * swgl_StepSize, middle);
    pos.xz += pos_step.xz * float(end - start);
    while (swgl_SpanLength > 0) {
        swgl_commitColorRGBA8(shadow_at(pos, v_color));
        pos.xz += pos_step.xz;
    }
}
#endif
'''))
ed('swgl/src/composite.h', ('''void copy_row<true, uint32_t>(uint32_t* dst, const uint32_t* src, int span) {
''', '''void copy_row<true, uint32_t>(uint32_t* dst, const uint32_t* src, int span) {
#ifdef USE_G5YUV
  g5_over_span(dst, src, span);
  return;
#endif
'''))
ed('../2d/Swizzle.cpp', ('''#define FORMAT_CASE_CALL(...) __VA_ARGS__(aSrc, srcGap, aDst, dstGap, size)

#ifdef USE_SSE2
  if (mozilla::supports_sse2()) switch (FORMAT_KEY(aSrcFormat, aDstFormat)) {
      SWIZZLE_SSE2(SurfaceFormat::B8G8R8A8, SurfaceFormat::R8G8B8A8)
''', '''#ifdef G5_SWIZZLE
  if (aSrcFormat == SurfaceFormat::B8G8R8A8 &&
      aDstFormat == SurfaceFormat::A8R8G8B8) {
    for (int32_t y = 0; y < aSize.height; y++) {
      G5ReverseRow(aSrc + ptrdiff_t(y) * aSrcStride,
                   aDst + ptrdiff_t(y) * aDstStride, aSize.width);
    }
    return true;
  }
#endif

#define FORMAT_CASE_CALL(...) __VA_ARGS__(aSrc, srcGap, aDst, dstGap, size)

#ifdef USE_SSE2
  if (mozilla::supports_sse2()) switch (FORMAT_KEY(aSrcFormat, aDstFormat)) {
      SWIZZLE_SSE2(SurfaceFormat::B8G8R8A8, SurfaceFormat::R8G8B8A8)
'''), ('''bool SwizzleData(const uint8_t* aSrc, int32_t aSrcStride,
                 SurfaceFormat aSrcFormat, uint8_t* aDst, int32_t aDstStride,
''', '''#if defined(__ALTIVEC__) && !defined(__VSX__) && defined(__BYTE_ORDER__) && \\
    __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
}  // namespace gfx
}  // namespace mozilla
#  include <altivec.h>
#  undef vector
#  undef pixel
#  undef bool
namespace mozilla {
namespace gfx {
#  define G5_SWIZZLE 1
// PowerOS: every picture that Firefox draws in software goes through this on
// its way to a big-endian X server: the 4 bytes of each pixel in reverse order.
static void G5ReverseRow(const uint8_t* aSrc, uint8_t* aDst, int32_t aLength) {
  const uint32_t* s = reinterpret_cast<const uint32_t*>(aSrc);
  uint32_t* d = reinterpret_cast<uint32_t*>(aDst);
  for (; aLength > 0 && (uintptr_t(d) & 15); aLength--) {
    *d++ = __builtin_bswap32(*s++);
  }
  const __vector unsigned char reverse = {3,  2,  1, 0, 7,  6,  5,  4,
                                          11, 10, 9, 8, 15, 14, 13, 12};
  const __vector unsigned char turn =
      vec_lvsl(0, reinterpret_cast<const unsigned char*>(s));
  const __vector unsigned char pick = vec_perm(turn, turn, reverse);
  for (; aLength >= 8; aLength -= 8, s += 8, d += 8) {
    const unsigned char* p = reinterpret_cast<const unsigned char*>(s);
    unsigned char* q = reinterpret_cast<unsigned char*>(d);
    __vector unsigned char a = vec_ld(0, p), b = vec_ld(15, p);
    __vector unsigned char c = vec_ld(16, p), e = vec_ld(31, p);
    vec_st(vec_perm(a, b, pick), 0, q);
    vec_st(vec_perm(c, e, pick), 16, q);
  }
  for (; aLength > 0; aLength--) *d++ = __builtin_bswap32(*s++);
}
#endif

bool SwizzleData(const uint8_t* aSrc, int32_t aSrcStride,
                 SurfaceFormat aSrcFormat, uint8_t* aDst, int32_t aDstStride,
'''))
print('ok')
