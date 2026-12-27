// masker.cc: rows of the rounded mask, the fast way against the slow way (4 pixels at a time) for millions of random shapes, and the time of both
#include "gl.cc"
#include <sys/time.h>
static double now() { timeval t; gettimeofday(&t, 0); return t.tv_sec + t.tv_usec * 1e-6; }
static double rnd() { return rand() / (double)RAND_MAX; }
int main(int argc, char** argv) {
  srand(argc > 1 ? atoi(argv[1]) : 1);
  static ps_quad_mask_FAST_PATH_frag f; fragment_shader = &f; blend_key = BLEND_KEY(GL_ZERO, GL_SRC_COLOR); swgl_ClipFlags = 0;
  static uint32_t a[1200] __attribute__((aligned(16))), b[1200], s[1200];
  long rows = 0, px = 0, badrows = 0, one = 0, more = 0, fast = 0; int shown = 0; double tf = 0, ts = 0;
  int kinds = argc > 3 ? atoi(argv[3]) : -1; double end = now() + (argc > 2 ? atof(argv[2]) : 15);
  while (now() < end) {
    float w = (rnd() < .5 ? 3 + rnd() * 40 : 3 + rnd() * 400), h = (rnd() < .5 ? 3 + rnd() * 40 : 3 + rnd() * 300);
    if (rnd() < .3) { w = roundf(w); h = roundf(h); }
    float hw = w / 2, hh = h / 2, m = min(hw, hh); float r[4]; int k = rand() % 6;
    for (int i = 0; i < 4; i++) r[i] = k == 0 ? 0 : k == 1 ? m : k == 2 ? min(m, 12.f) : k == 3 ? m * (float)rnd() : (k == 4 && i % 2) ? 0 : m * .5f;
    f.v_clip_size = vec2_scalar(hw, hh); f.v_clip_radii = vec4_scalar(r[0], r[1], r[2], r[3]); f.vClipMode = vec2_scalar(rand() % 4 == 0, 0);
    int kind = kinds >= 0 ? kinds : rand() % 4; float scale = kind == 1 ? .1f + rnd() * 5 : 1, ang = kind >= 2 ? rnd() * 6.2831853f : 0, sx = scale * cosf(ang), sy = scale * sinf(ang);
    if (kind == 0 && rand() % 8 == 0) sx = -1;
    int len = 4 * (1 + rand() % (int)(min(1100.f, (w + h) / scale + 8) / 4)), o = rand() % 4;
    float W = rand() % 16 == 0 ? 2.0f : 1.0f; float y0 = (rnd() * 2.1f - 1.05f) * hh, x0 = -hw - (rnd() * 6 - 2) * scale;
    if (rnd() < .3) { x0 = roundf(x0) + .5f; y0 = roundf(y0) + .5f; }
    if (kind >= 2) { float t = rnd() * 6.2831853f; x0 = cosf(t) * hw * 1.2f; y0 = sinf(t) * hh * 1.2f; if (x0 * sx + y0 * sy > 0) { sx = -sx; sy = -sy; } }
    float in[4] = {x0 * W, y0 * W, 0, W}, st[4] = {sx * W, sy * W, 0, 0};
    for (int i = 0; i < len + 8; i++) s[i] = rand() % 3 ? 0xffffffffu : rand() * 2u;
    memcpy(a + 0, s, 4 * (len + 8)); memcpy(b, s, 4 * (len + 8));
    double t0 = now(); fragment_shader->init_span(in, st); int d = fragment_shader->draw_span(a + o, len); if (d) fast++;
    for (int i = d; i < len; i += 4) { fragment_shader->run(); discard_output<false>(a + o + i); }
    double t1 = now(); fragment_shader->init_span(in, st); for (int i = 0; i < len; i += 4) { fragment_shader->run(); discard_output<false>(b + o + i); }
    double t2 = now(); tf += t1 - t0; ts += t2 - t1; rows++; px += len; bool bad = false;
    for (int i = 0; i < len + 8; i++) if (a[i] != b[i]) { int dm = 0; for (int c = 0; c < 32; c += 8) dm = max(dm, abs((int)(a[i] >> c & 255) - (int)(b[i] >> c & 255))); if (dm > 1) { more++; bad = true; if (shown++ < 6) printf("pixel %d of %d (start %d): fast %08x slow %08x was %08x, box %g x %g radii %g %g %g %g mode %g, from %g %g step %g %g w %g\n", i - o, len, o, a[i], b[i], s[i], hw, hh, r[0], r[1], r[2], r[3], f.vClipMode.x, x0, y0, sx, sy, W); } else one++; }
    badrows += bad;
  }
  printf("%ld rows (%ld the fast way), %ld pixels: %ld differ by 1 of 255, %ld by more (%ld rows); fast %.1f ns per pixel, slow %.1f\n", rows, fast, px, one, more, badrows, tf * 1e9 / px, ts * 1e9 / px);
  return more != 0;
}
