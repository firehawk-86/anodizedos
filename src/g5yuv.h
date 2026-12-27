/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

// PowerOS: video (planar YUV, 8 bit) to B, G, R, A for the PowerPC 970, 16
// pixels at a time with plain AltiVec, big-endian. The general code of SWGL
// does 4 pixels at a time and builds its vectors from small pieces through
// memory, which stalls the 970 on every piece.
//
// Every output row: 1. blend two source rows into a line buffer (exact same
// rounding as SWGL), 2. blend neighbours in the line with ready-made permute
// tables (the steps are the same for every row), 3. colours.

#ifndef G5YUV_H
#define G5YUV_H

#include <altivec.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

namespace g5yuv {

typedef __vector unsigned char vu8;
typedef __vector signed short vs16;
typedef __vector unsigned short vu16;

struct Plane {
  const uint8_t* buf;
  int width, height, stride;
};

struct Matrix {
  int16_t bu, rv, gu, gv;  // 6 bits of fraction
  uint16_t y;              // 7 bits of fraction
  int16_t yBias, uvBias;
};

// One block of 16 output pixels, in two halves of 8 that each look at 32
// bytes of the line from their own start.
struct Step {
  vu8 perm[2][2];  // [half][left or right neighbour], in the first 8 bytes
  vu8 frac;        // 0..127 for the right neighbour
  int32_t base[2];
  int32_t one;  // both halves fit in the 32 bytes from base[0]
  int32_t pad;
  vu8 permAll[2];
};

// floor, which is a function call on a 970
static inline int64_t down(double v) {
  int64_t i = int64_t(v);
  return i - (double(i) > v);
}

template <typename T>
static inline __attribute__((always_inline)) T splat16(int v) {
  union {
    int16_t s[8];
    T v;
  } u;
  for (int i = 0; i < 8; i++) u.s[i] = int16_t(v);
  return u.v;
}

static inline __attribute__((always_inline)) vu8 splat8(int v) {
  union {
    uint8_t s[16];
    vu8 v;
  } u;
  for (int i = 0; i < 16; i++) u.s[i] = uint8_t(v);
  return u.v;
}

// a + (b - a) * f / 128, rounded down, for 16 bytes
static inline __attribute__((always_inline)) vu8 mix(vu8 a, vu8 b, vu8 fa,
                                                     vu8 fb, vu16 seven,
                                                     vu8 low) {
  vu16 e = vec_add(vec_mule(a, fa), vec_mule(b, fb));
  vu16 o = vec_add(vec_mulo(a, fa), vec_mulo(b, fb));
  e = vec_sr(e, seven);
  o = vec_sr(o, seven);
  return vec_perm((vu8)e, (vu8)o, low);
}

// line[0..n) = the source row(s) from pixel x0 on; line is aligned
static inline void vertical(uint8_t* line, const uint8_t* r0,
                            const uint8_t* r1, int n, int frac) {
  // every load touches at least one byte that is needed, so never a page that
  // is not there
  const vu8 s0 = vec_lvsl(0, r0);
  if (!frac) {
    for (int i = 0; i < n; i += 16) {
      vec_st(vec_perm(vec_ld(i, r0), vec_ld(i + 15 < n ? i + 15 : n - 1, r0),
                      s0),
             i, line);
    }
    return;
  }
  const vu8 s1 = vec_lvsl(0, r1);
  const vu8 fa = splat8(128 - frac), fb = splat8(frac);
  const vu16 seven = vec_splat_u16(7);
  const vu8 low = {1, 17, 3, 19, 5, 21, 7, 23, 9, 25, 11, 27, 13, 29, 15, 31};
  for (int i = 0; i < n; i += 16) {
    int last = i + 15 < n ? i + 15 : n - 1;
    vec_st(mix(vec_perm(vec_ld(i, r0), vec_ld(last, r0), s0),
               vec_perm(vec_ld(i, r1), vec_ld(last, r1), s1), fa, fb, seven,
               low),
           i, line);
  }
}

// How the output pixels of a row look at the line. pos0 and step in pixels of
// this plane, already moved by half a pixel. Returns false when it is not
// possible (steps too large). x0 and n: the part of the source row in use.
static inline bool plan(Step* st, int span, double pos0, double step, int width,
                        int* x0, int* n, bool* plain) {
  if (step <= 0 || step > 4) return false;
  auto at = [&](int i, int& ix, int& f) {
    int64_t p = down((pos0 + i * step) * 32768.0);
    ix = int(p >> 15);
    f = int(p >> 8) & 127;
    if (ix < 0) {
      ix = 0;
      f = 0;
    }
    if (ix > width - 2) {
      ix = width - 1;
      f = 0;
    }
  };
  int a, b, f;
  at(0, a, f);
  at(span - 1, b, f);
  *x0 = a;
  *n = (b + 2 > width ? width : b + 2) - a;
  bool same = true;
  for (int i = 0; i < span; i += 16) {
    Step& s = st[i / 16];
    alignas(16) uint8_t l[2][16], r[2][16], fr[16], la[16], ra[16];
    int ix[16];
    memset(l, 0, sizeof l);
    memset(r, 0, sizeof r);
    for (int k = 0; k < 16; k++) {
      at(i + k < span ? i + k : span - 1, ix[k], f);
      ix[k] -= a;
      fr[k] = uint8_t(f);
      if (i + k < span && (f || ix[k] != i + k)) same = false;
    }
    s.base[0] = ix[0];
    s.base[1] = ix[8];
    s.one = ix[15] + 1 - ix[0] <= 31;
    for (int k = 0; k < 16; k++) {
      int d = ix[k] - s.base[k / 8];
      if (d > 30) return false;
      l[k / 8][k & 7] = uint8_t(d);
      r[k / 8][k & 7] = uint8_t(d + 1);
      la[k] = uint8_t((ix[k] - ix[0]) & 31);
      ra[k] = uint8_t((ix[k] - ix[0] + 1) & 31);
    }
    s.perm[0][0] = vec_ld(0, l[0]);
    s.perm[0][1] = vec_ld(0, r[0]);
    s.perm[1][0] = vec_ld(0, l[1]);
    s.perm[1][1] = vec_ld(0, r[1]);
    s.permAll[0] = vec_ld(0, la);
    s.permAll[1] = vec_ld(0, ra);
    s.frac = vec_ld(0, fr);
  }
  *plain = same;
  return true;
}

static inline __attribute__((always_inline)) vu8 across(
    const uint8_t* line, const Step& s, vu8 full, vu16 seven, vu8 low) {
  vu8 a, b;
  const uint8_t* p = line + s.base[0];
  vu8 sh = vec_lvsl(0, p);
  vu8 v0 = vec_ld(0, p), v1 = vec_ld(16, p), v2 = vec_ld(32, p);
  vu8 w0 = vec_perm(v0, v1, sh), w1 = vec_perm(v1, v2, sh);
  if (__builtin_expect(s.one, 1)) {
    a = vec_perm(w0, w1, s.permAll[0]);
    b = vec_perm(w0, w1, s.permAll[1]);
  } else {
    vu8 a0 = vec_perm(w0, w1, s.perm[0][0]), b0 = vec_perm(w0, w1, s.perm[0][1]);
    p = line + s.base[1];
    sh = vec_lvsl(0, p);
    v0 = vec_ld(0, p);
    v1 = vec_ld(16, p);
    v2 = vec_ld(32, p);
    w0 = vec_perm(v0, v1, sh);
    w1 = vec_perm(v1, v2, sh);
    vu8 a1 = vec_perm(w0, w1, s.perm[1][0]), b1 = vec_perm(w0, w1, s.perm[1][1]);
    const vu8 halves = {0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 21, 22, 23};
    a = vec_perm(a0, a1, halves);
    b = vec_perm(b0, b1, halves);
  }
  return mix(a, b, vec_sub(full, s.frac), s.frac, seven, low);
}

// srcX.. in pixels of the Y plane for the middle of the first output pixel;
// already moved by half a pixel (so 0.0 = exactly the first source pixel).
static bool convert(uint8_t* dest, int destStride, int span, int rows,
                    const Plane& yp, const Plane& up, const Plane& vp,
                    double yx, double yy, double ydx, double ydy, double cx,
                    double cy, double cdx, double cdy, const Matrix& m) {
  if (span < 1 || rows < 1 || yp.width < 2 || up.width < 2 ||
      up.width != vp.width || up.height != vp.height || up.stride != vp.stride) {
    return false;
  }
  const int blocks = (span + 15) / 16;
  // the tables, three lines (with room to read on) and one output row
  const size_t lineY = (size_t(yp.width) + 95) & ~size_t(15),
               lineC = (size_t(up.width) + 95) & ~size_t(15);
  const size_t need = 2 * blocks * sizeof(Step) + lineY + 2 * lineC +
                      size_t(blocks) * 64 + 16;
  uint8_t* mem = (uint8_t*)malloc(need);
  if (!mem) return false;
  uint8_t* q = (uint8_t*)((uintptr_t(mem) + 15) & ~uintptr_t(15));
  Step* ys = (Step*)q;
  Step* cs = ys + blocks;
  uint8_t* ly = (uint8_t*)(cs + blocks);
  uint8_t* lu = ly + lineY;
  uint8_t* lv = lu + lineC;
  uint8_t* out = lv + lineC;
  int yx0, yn, cx0, cn;
  bool yplain, cplain;
  if (!plan(ys, span, yx, ydx, yp.width, &yx0, &yn, &yplain) ||
      !plan(cs, span, cx, cdx, up.width, &cx0, &cn, &cplain)) {
    free(mem);
    return false;
  }
  const vu16 seven = vec_splat_u16(7), one = vec_splat_u16(1),
             six = vec_splat_u16(6);
  const vu8 low = {1, 17, 3, 19, 5, 21, 7, 23, 9, 25, 11, 27, 13, 29, 15, 31};
  const vu8 full = splat8(128), zero = vec_splat_u8(0), opaque = splat8(255);
  const vs16 bu = splat16<vs16>(m.bu), rv = splat16<vs16>(m.rv),
             gu = splat16<vs16>(m.gu), gv = splat16<vs16>(m.gv),
             yb = splat16<vs16>(m.yBias), cb = splat16<vs16>(m.uvBias),
             z16 = vec_splat_s16(0);
  const vu16 yc = splat16<vu16>(m.y), zu16 = vec_splat_u16(0);

  auto row = [](double pos, int height, int& off, int& next, int& frac) {
    int64_t p = down(pos * 128.0);
    int v = int(p >> 7);
    frac = int(p) & 127;
    next = v >= 0 && v < height - 1;
    if (!next) frac = 0;
    off = v < 0 ? 0 : v > height - 1 ? height - 1 : v;
  };
  int hadOff = -1, hadFrac = -1;
  for (int r = 0; r < rows; r++, dest += destStride) {
    int off, next, frac;
    row(yy + r * ydy, yp.height, off, next, frac);
    const uint8_t* p = yp.buf + ptrdiff_t(off) * yp.stride + yx0;
    vertical(ly, p, p + (next ? yp.stride : 0), yn, frac);
    memset(ly + yn, ly[yn - 1], 48);
    row(cy + r * cdy, up.height, off, next, frac);
    if (off != hadOff || frac != hadFrac) {
      p = up.buf + ptrdiff_t(off) * up.stride + cx0;
      vertical(lu, p, p + (next ? up.stride : 0), cn, frac);
      memset(lu + cn, lu[cn - 1], 48);
      p = vp.buf + ptrdiff_t(off) * vp.stride + cx0;
      vertical(lv, p, p + (next ? vp.stride : 0), cn, frac);
      memset(lv + cn, lv[cn - 1], 48);
      hadOff = off;
      hadFrac = frac;
    }
    const bool direct = !(uintptr_t(dest) & 15) && !(span & 15);
    uint8_t* d = direct ? dest : out;
    for (int b = 0; b < blocks; b++, d += 64) {
      __builtin_prefetch(d + 256, 1);
      vu8 y = yplain ? vec_ld(b * 16, ly) : across(ly, ys[b], full, seven, low);
      vu8 u = cplain ? vec_ld(b * 16, lu) : across(lu, cs[b], full, seven, low);
      vu8 v = cplain ? vec_ld(b * 16, lv) : across(lv, cs[b], full, seven, low);
      vs16 rb[2], rg[2], rr[2];
      for (int h = 0; h < 2; h++) {
        vu16 y16 = (vu16)(h ? vec_mergel(zero, y) : vec_mergeh(zero, y));
        vs16 u16 =
            vec_sub((vs16)(h ? vec_mergel(zero, u) : vec_mergeh(zero, u)), cb);
        vs16 v16 =
            vec_sub((vs16)(h ? vec_mergel(zero, v) : vec_mergeh(zero, v)), cb);
        vs16 l = vec_sub((vs16)vec_sr(vec_mladd(y16, yc, zu16), one), yb);
        rb[h] = vec_sra(vec_adds(l, vec_mladd(u16, bu, z16)), six);
        rr[h] = vec_sra(vec_adds(l, vec_mladd(v16, rv, z16)), six);
        rg[h] = vec_sra(vec_adds(l, vec_adds(vec_mladd(u16, gu, z16),
                                             vec_mladd(v16, gv, z16))),
                        six);
      }
      vu8 B = vec_packsu(rb[0], rb[1]), G = vec_packsu(rg[0], rg[1]),
          R = vec_packsu(rr[0], rr[1]);
      vu8 br0 = vec_mergeh(B, R), br1 = vec_mergel(B, R);
      vu8 ga0 = vec_mergeh(G, opaque), ga1 = vec_mergel(G, opaque);
      vec_st(vec_mergeh(br0, ga0), 0, d);
      vec_st(vec_mergel(br0, ga0), 16, d);
      vec_st(vec_mergeh(br1, ga1), 32, d);
      vec_st(vec_mergel(br1, ga1), 48, d);
    }
    if (!direct) memcpy(dest, out, size_t(span) * 4);
  }
  free(mem);
  return true;
}

}  // namespace g5yuv

#endif
