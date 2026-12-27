/* gltex.c: does a picture that is sent to the 3D card come back right? Tries the ways VLC and mpv use (format, width, row length, whole or partial upload), draws each 1:1 with a shader and reads it back.
 * Prints per combination how many points are wrong and the first wrong one. For the VLC stripes on the X1900 (2026-12-23). */
#define GL_GLEXT_PROTOTYPES
#include <GL/gl.h>
#include <GL/glx.h>
#include <GL/glext.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned char val(int x, int y) { return (x * 7 + y * 13 + (x >> 5) * 31) & 255; }
static const char *vs = "attribute vec2 p; attribute vec2 t; varying vec2 v; void main(){ v=t; gl_Position=vec4(p,0.0,1.0); }";
static const char *fs = "uniform sampler2D s; varying vec2 v; void main(){ gl_FragColor=vec4(texture2D(s,v).rrr,1.0); }";
static GLuint sh(GLenum t, const char *s) { GLuint o = glCreateShader(t); glShaderSource(o, 1, &s, 0); glCompileShader(o); GLint k; glGetShaderiv(o, GL_COMPILE_STATUS, &k); if (!k) { char l[500]; glGetShaderInfoLog(o, 500, 0, l); printf("shader: %s\n", l); exit(1); } return o; }
int main(void) {
    Display *d = XOpenDisplay(0); int a[] = { GLX_RGBA, GLX_RED_SIZE, 8, GLX_GREEN_SIZE, 8, GLX_BLUE_SIZE, 8, None }; XVisualInfo *v = glXChooseVisual(d, 0, a); GLXContext c = glXCreateContext(d, v, 0, True);
    XSetWindowAttributes w = { .colormap = XCreateColormap(d, RootWindow(d, 0), v->visual, AllocNone), .override_redirect = True };
    Window W = XCreateWindow(d, RootWindow(d, 0), 0, 0, 64, 64, 0, v->depth, InputOutput, v->visual, CWColormap | CWOverrideRedirect, &w); XMapWindow(d, W); glXMakeCurrent(d, W, c);
    printf("%s | %s | npot %d rg %d\n", glGetString(GL_RENDERER), glGetString(GL_VERSION), !!strstr((char *)glGetString(GL_EXTENSIONS), "GL_ARB_texture_non_power_of_two"), !!strstr((char *)glGetString(GL_EXTENSIONS), "GL_ARB_texture_rg"));
    GLuint P = glCreateProgram(); glAttachShader(P, sh(GL_VERTEX_SHADER, vs)); glAttachShader(P, sh(GL_FRAGMENT_SHADER, fs)); glBindAttribLocation(P, 0, "p"); glBindAttribLocation(P, 1, "t"); glLinkProgram(P); glUseProgram(P);
    struct { const char *n; GLenum i, f; int b; } F[] = { { "L8", GL_LUMINANCE, GL_LUMINANCE, 1 }, { "R8", GL_RED, GL_RED, 1 }, { "R8s", GL_R8, GL_RED, 1 }, { "RG8", GL_RG8, GL_RG, 2 }, { "RGBA", GL_RGBA, GL_RGBA, 4 } };
    int S[][3] = { { 1920, 1080, 1920 }, { 1920, 1080, 1984 }, { 1920, 1088, 2048 }, { 1280, 720, 1280 }, { 1280, 720, 1344 }, { 960, 540, 960 }, { 960, 540, 992 }, { 640, 360, 640 }, { 640, 360, 704 } };
    for (unsigned f = 0; f < 5; f++) for (unsigned s = 0; s < 9; s++) for (int m = 0; m < 3; m++) { /* m: 0 TexImage with data, 1 empty TexImage + SubImage, 2 the same in a second round (texture in use) */
        int w_ = S[s][0], h = S[s][1], r = S[s][2], b = F[f].b; unsigned char *p = calloc(r * b, h + 1); for (int y = 0; y < h; y++) for (int x = 0; x < w_; x++) for (int k = 0; k < b; k++) p[(y * r + x) * b + k] = val(x, y);
        GLuint T, R, B; glGenTextures(1, &T); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, T); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glPixelStorei(GL_UNPACK_ROW_LENGTH, r); glTexImage2D(GL_TEXTURE_2D, 0, F[f].i, w_, h, 0, F[f].f, GL_UNSIGNED_BYTE, m ? 0 : p); if (m) glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, w_, h, F[f].f, GL_UNSIGNED_BYTE, p); glPixelStorei(GL_UNPACK_ROW_LENGTH, 0);
        glGenTextures(1, &R); glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D, R); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w_, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, 0);
        glGenFramebuffers(1, &B); glBindFramebuffer(GL_FRAMEBUFFER, B); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, R, 0); GLenum st = glCheckFramebufferStatus(GL_FRAMEBUFFER);
        glViewport(0, 0, w_, h); static const float q[] = { -1, -1, 0, 0, 1, -1, 1, 0, -1, 1, 0, 1, 1, 1, 1, 1 }; glVertexAttribPointer(0, 2, GL_FLOAT, 0, 16, q); glVertexAttribPointer(1, 2, GL_FLOAT, 0, 16, q + 2); glEnableVertexAttribArray(0); glEnableVertexAttribArray(1); glUniform1i(glGetUniformLocation(P, "s"), 0);
        for (int k = 0; k < (m == 2 ? 2 : 1); k++) { if (k) { glActiveTexture(GL_TEXTURE0); glPixelStorei(GL_UNPACK_ROW_LENGTH, r); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, w_, h, F[f].f, GL_UNSIGNED_BYTE, p); glPixelStorei(GL_UNPACK_ROW_LENGTH, 0); } glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); }
        unsigned char *o = malloc(w_ * h * 4); glReadPixels(0, 0, w_, h, GL_RGBA, GL_UNSIGNED_BYTE, o); long bad = 0; int fx = -1, fy = -1; for (int y = 0; y < h; y++) for (int x = 0; x < w_; x++) if (abs(o[(y * w_ + x) * 4] - val(x, y)) > 1) { if (!bad++) fx = x, fy = y; }
        printf("%-4s %4dx%-4d row %4d way %d: %s", F[f].n, w_, h, r, m, bad ? "WRONG" : "good"); if (bad) printf(" %ld of %d, first at %d,%d: %d instead of %d", bad, w_ * h, fx, fy, o[(fy * w_ + fx) * 4], val(fx, fy)); printf("%s%s\n", st == GL_FRAMEBUFFER_COMPLETE ? "" : " (no framebuffer)", glGetError() ? " (GL error)" : ""); fflush(stdout);
        glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(1, &B); glDeleteTextures(1, &T); glDeleteTextures(1, &R); free(p); free(o); }
    return 0; }
