// randje.cc FILE SEED: random boxes (size, place, overlap, depth, blend, scale, colour) drawn over each other; writes the pictures, to compare two versions of the row code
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
  FILE* o = fopen(argv[1], "wb"); srand(atoi(argv[2])); static Texture none; long n = 0;
  for (int pic = 0; pic < 40; pic++) {
    for (int i = 0; i < 1024 * 512; i++) ((uint32_t*)col.buf)[i] = 0xff000000u | i * 2654435761u >> 8;
    dep.init_depth_runs(0xFFFFFF); bool depth = pic & 1;
    for (int q = 0; q < 500; q++, n++) {
      int w = rand() % 3 ? 1 + rand() % 40 : 1 + rand() % 500, h = 1 + rand() % 40, x = rand() % 4 ? rand() % 1024 : 1024 - w + rand() % 5 - 2, y = rand() % 500, sx = rand() % 1200, sy = rand() % 700;
      int mode = rand() % 3 > 0, blend = rand() % 3 > 0, scale = rand() % 8 == 0; float k = scale ? .5f + rand() % 100 / 60.f : 1;
      f.v_flags = ivec4_scalar(mode, 0, 0, 0); float al = blend ? rand() % 256 / 255.f : 1; f.v_color = mode && rand() % 2 ? vec4_scalar(1, 1, 1, 1) : vec4_scalar(al * .3f, al * .9f, al * .5f, al);
      ctx->blend = blend; ctx->blend_key = blend ? BLEND_KEY(GL_ONE, GL_ONE_MINUS_SRC_ALPHA) : BLEND_KEY_NONE; ctx->depthfunc = GL_LEQUAL; ctx->depthmask = !blend && rand() % 2;
      float X = x, Y = y, W = w, H = h; if (rand() % 6 == 0) { X += .25f * (rand() % 4); W += .25f * (rand() % 4); }
      Point2D p[4] = {{X, Y}, {X + W, Y}, {X + W, Y + H}, {X, Y + H}};
      float u0 = sx / 2048.f, v0 = sy / 1024.f, u1 = (sx + W * k) / 2048.f, v1 = (sy + H * k) / 1024.f;
      Interpolants t[4]; memset(t, 0, sizeof t); float uv[4][2] = {{u0, v0}, {u1, v0}, {u1, v1}, {u0, v1}}; for (int i = 0; i < 4; i++) memcpy(&t[i], uv[i], 8);
      ClipRect c(col); draw_quad_spans<uint32_t>(4, p, rand() % 1000, t, col, depth ? dep : none, c);
    }
    fwrite(col.buf, 1, col.stride() * col.height, o);
  }
  fclose(o); printf("%ld boxes\n", n);
}
