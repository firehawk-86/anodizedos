// vlakjes.cc: what one row of a small picture or coloured box costs in SWGL, with depth rows like in a page tile
#include "gl.cc"
#include <sys/time.h>
static double now() { timeval t; gettimeofday(&t, 0); return t.tv_sec + t.tv_usec * 1e-6; }
static uint32_t sum(const Texture& t) { uint32_t h = 0; for (size_t i = 0; i < t.stride() / 4 * (size_t)t.height; i++) h = h * 31 + ((uint32_t*)t.buf)[i]; return h; }
int main(int argc, char** argv) {
  MakeCurrent(CreateContext());
  size_t a1 = ctx->textures.insert(), a2 = ctx->textures.insert(), a3 = ctx->textures.insert();
  Texture& col = ctx->textures[a1]; set_tex_storage(col, GL_RGBA8, 1024, 512);
  Texture& dep = ctx->textures[a2]; set_tex_storage(dep, GL_DEPTH_COMPONENT24, 1024, 512);
  Texture& src = ctx->textures[a3]; set_tex_storage(src, GL_RGBA8, 2048, 1024);
  uint32_t* s = (uint32_t*)src.buf; for (int i = 0; i < 2048 * 1024; i++) { uint32_t a = (i / 97) % 3 == 0 ? 255 : (i / 97) % 3 == 1 ? 0 : (i * 7) & 255; s[i] = __builtin_bswap32(a << 24 | (i % (a + 1)) << 16 | (i / 3 % (a + 1)) << 8 | (i / 7 % (a + 1))); }
  static ps_quad_textured_TEXTURE_2D_frag f; static sampler2D_impl smp; fragment_shader = &f; vertex_shader = &f; init_sampler(&smp, src); smp.filter = TextureFilter::LINEAR; f.sColor0 = &smp;
  f.v_color = vec4_scalar(1, 1, 1, 1); f.v_uv0_sample_bounds = vec4_scalar(0, 0, 1, 1); f.gl_FragCoord.w = 1; swgl_ClipFlags = 0;
  struct K { const char* n; int mode, w, h; float scale; int blend, depth; } T[] = {
    {"over 90x90 1:1", 1, 90, 90, 1, 1, 1}, {"over 90x90 1:1 no depth", 1, 90, 90, 1, 1, 0}, {"over 24x24 1:1", 1, 24, 24, 1, 1, 1}, {"over 8x24 1:1", 1, 8, 24, 1, 1, 1},
    {"over 90x90 smaller", 1, 90, 90, 1.5f, 1, 1}, {"over 90x90 bigger", 1, 90, 90, .7f, 1, 1}, {"copy 200x90 1:1", 1, 200, 90, 1, 0, 1}, {"colour 90x90 opaque", 0, 90, 90, 1, 0, 1}, {"colour 500x90 opaque", 0, 500, 90, 1, 0, 1}, {"colour 90x90 half", 0, 90, 90, 1, 1, 1}};
  int only = argc > 1 ? atoi(argv[1]) : -1, times = argc > 2 ? atoi(argv[2]) : 60;
  for (auto& k : T) {
    if (only >= 0 && &k != &T[only]) continue;
    memset(col.buf, 0x7f, col.stride() * col.height); dep.init_depth_runs(0xFFFFFF); srand(5);
    f.v_flags = ivec4_scalar(k.mode, 0, 0, 0); f.v_color = k.mode ? vec4_scalar(1, 1, 1, 1) : k.blend ? vec4_scalar(.2f, .1f, .3f, .5f) : vec4_scalar(.2f, .4f, .6f, 1);
    ctx->blend = k.blend; ctx->blend_key = k.blend ? BLEND_KEY(GL_ONE, GL_ONE_MINUS_SRC_ALPHA) : BLEND_KEY_NONE; ctx->depthfunc = GL_LEQUAL; ctx->depthmask = !k.blend;
    static Texture none; long rows = 0; double t = 0;
    for (int r = 0; r < times; r++) {
      if (!k.blend) dep.init_depth_runs(0xFFFFFF);
      double t0 = now();
      for (int q = 0; q < 24; q++) {
        int x = rand() % (1024 - k.w), y = rand() % (512 - k.h), sx = rand() % 1200, sy = rand() % 700; float w = k.w, h = k.h;
        Point2D p[4] = {{(float)x, (float)y}, {x + w, (float)y}, {x + w, y + h}, {(float)x, y + h}};
        float u0 = sx / 2048.f, v0 = sy / 1024.f, u1 = (sx + w * k.scale) / 2048.f, v1 = (sy + h * k.scale) / 1024.f;
        Interpolants o[4]; memset(o, 0, sizeof o); float uv[4][2] = {{u0, v0}, {u1, v0}, {u1, v1}, {u0, v1}}; for (int i = 0; i < 4; i++) memcpy(&o[i], uv[i], 8);
        ClipRect c(col); draw_quad_spans<uint32_t>(4, p, 1000 - q, o, col, k.depth ? dep : none, c); rows += k.h;
      }
      t += now() - t0;
    }
    if (getenv("DUMP")) { char n[99]; snprintf(n, 99, "%s.%d", getenv("DUMP"), int(&k - T)); FILE* o = fopen(n, "wb"); fwrite(col.buf, 1, col.stride() * col.height, o); fclose(o); }
    printf("%-26s %7.0f ns per row %6.1f ns per pixel  check %08x\n", k.n, t * 1e9 / rows, t * 1e9 / rows / k.w, sum(col));
  }
}
