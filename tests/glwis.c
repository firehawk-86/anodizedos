/* glwis.c: does glClear give the right colour back? clear to 200,80,160,255 and read it, for a texture and a renderbuffer, whole and through a scissor, then draw over it. (WebGL in Firefox gave 255,160,80,200 after a clear, 2026-12-24) */
#define GL_GLEXT_PROTOTYPES
#include <GL/gl.h>
#include <GL/glx.h>
#include <GL/glext.h>
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    Display *d = XOpenDisplay(0); int a[] = { GLX_RGBA, GLX_RED_SIZE, 8, None }; XVisualInfo *v = glXChooseVisual(d, 0, a); GLXContext c = glXCreateContext(d, v, 0, True);
    XSetWindowAttributes w = { .colormap = XCreateColormap(d, RootWindow(d, 0), v->visual, AllocNone), .override_redirect = True };
    Window W = XCreateWindow(d, RootWindow(d, 0), 0, 0, 16, 16, 0, v->depth, InputOutput, v->visual, CWColormap | CWOverrideRedirect, &w); glXMakeCurrent(d, W, c); printf("%s\n", glGetString(GL_RENDERER));
    GLenum F[][3] = { { GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE }, { GL_RGB8, GL_RGB, GL_UNSIGNED_BYTE }, { GL_RGBA8, GL_BGRA, GL_UNSIGNED_BYTE }, { GL_RGBA8, GL_BGRA, GL_UNSIGNED_INT_8_8_8_8_REV } };
    for (int s = 16; s <= 300; s += 284) for (int f = 0; f < 4; f++) for (int rb = 0; rb < 2; rb++) for (int sc = 0; sc < 2; sc++) for (int z = 0; z < 2; z++) {
        GLuint B, T, R, Z; glGenFramebuffers(1, &B); glBindFramebuffer(GL_FRAMEBUFFER, B);
        if (rb) { glGenRenderbuffers(1, &R); glBindRenderbuffer(GL_RENDERBUFFER, R); glRenderbufferStorage(GL_RENDERBUFFER, F[f][0], s, s); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, R); }
        else { glGenTextures(1, &T); glBindTexture(GL_TEXTURE_2D, T); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexImage2D(GL_TEXTURE_2D, 0, F[f][0], s, s, 0, F[f][1], F[f][2], 0); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, T, 0); }
        if (z) { glGenRenderbuffers(1, &Z); glBindRenderbuffer(GL_RENDERBUFFER, Z); glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH24_STENCIL8, s, s); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT, GL_RENDERBUFFER, Z); }
        glViewport(0, 0, s, s); if (sc) { glEnable(GL_SCISSOR_TEST); glScissor(0, 0, s - 2, s - 2); } else glDisable(GL_SCISSOR_TEST);
        glClearColor(200 / 255.f, 80 / 255.f, 160 / 255.f, 1); glClear(GL_COLOR_BUFFER_BIT | (z ? GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT : 0)); unsigned char p[4] = { 0 }, q[4] = { 0 }; glReadPixels(1, 1, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, p);
        glColor3ub(51, 102, 204); glBegin(GL_TRIANGLES); glVertex2f(-1, -1); glVertex2f(3, -1); glVertex2f(-1, 3); glEnd(); glReadPixels(1, 1, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, q);
        int ok = abs(p[0] - 200) < 2 && abs(p[1] - 80) < 2 && abs(p[2] - 160) < 2, o2 = abs(q[0] - 51) < 2 && abs(q[2] - 204) < 2;
        printf("%3d fmt %d %s scissor %d depth %d status %x: clear %d,%d,%d,%d %s  draw %d,%d,%d,%d %s\n", s, f, rb ? "rbuf" : "tex ", sc, z, glCheckFramebufferStatus(GL_FRAMEBUFFER), p[0], p[1], p[2], p[3], ok ? "good" : "WRONG", q[0], q[1], q[2], q[3], o2 ? "good" : "WRONG");
        glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(1, &B); }
    /* the same with edge smoothing (WebGL's default): clear and draw in a multisample renderbuffer, resolve to a texture, read that */
    for (int s = 16; s <= 300; s += 284) for (int n = 2; n <= 6; n += 2) for (int z = 0; z < 2; z++) for (int al = 0; al < 2; al++) for (int dr = 0; dr < 2; dr++) {
        GLuint B, C, T, R, Z; glDisable(GL_SCISSOR_TEST); glViewport(0, 0, s, s); glGenFramebuffers(1, &B); glBindFramebuffer(GL_FRAMEBUFFER, B); glGenRenderbuffers(1, &R); glBindRenderbuffer(GL_RENDERBUFFER, R); while (glGetError());
        glRenderbufferStorageMultisample(GL_RENDERBUFFER, n, al ? GL_RGBA8 : GL_RGB8, s, s); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, R); GLint real = 0; glGetRenderbufferParameteriv(GL_RENDERBUFFER, GL_RENDERBUFFER_SAMPLES, &real);
        if (z) { glGenRenderbuffers(1, &Z); glBindRenderbuffer(GL_RENDERBUFFER, Z); glRenderbufferStorageMultisample(GL_RENDERBUFFER, n, GL_DEPTH24_STENCIL8, s, s); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT, GL_RENDERBUFFER, Z); }
        if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) { printf("MSAA %d not possible\n", n); continue; }
        glClearColor(200 / 255.f, 80 / 255.f, 160 / 255.f, 1); glClear(GL_COLOR_BUFFER_BIT | (z ? GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT : 0));
        if (dr) { glColor3ub(51, 102, 204); glBegin(GL_TRIANGLES); glVertex2f(-1, -1); glVertex2f(-.5, -1); glVertex2f(-1, -.5); glEnd(); }   /* only a corner */
        glGenFramebuffers(1, &C); glBindFramebuffer(GL_FRAMEBUFFER, C); glGenTextures(1, &T); glBindTexture(GL_TEXTURE_2D, T); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexImage2D(GL_TEXTURE_2D, 0, al ? GL_RGBA8 : GL_RGB8, s, s, 0, GL_RGBA, GL_UNSIGNED_BYTE, 0); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, T, 0);
        glBindFramebuffer(GL_READ_FRAMEBUFFER, B); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, C); glBlitFramebuffer(0, 0, s, s, 0, 0, s, s, GL_COLOR_BUFFER_BIT, GL_NEAREST); glBindFramebuffer(GL_FRAMEBUFFER, C); unsigned char p[4] = { 0 }, q[4] = { 0 };
        glReadPixels(s - 3, s - 3, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, p); glReadPixels(1, 1, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, q); int ok = abs(p[0] - 200) < 2 && abs(p[1] - 80) < 2 && abs(p[2] - 160) < 2, o2 = !dr || (abs(q[0] - 51) < 2 && abs(q[2] - 204) < 2);
        printf("%3d MSAA %d (%d) alpha %d depth %d corner %d: clear %d,%d,%d,%d %s  draw %d,%d,%d,%d %s\n", s, n, real, al, z, dr, p[0], p[1], p[2], p[3], ok ? "good" : "WRONG", q[0], q[1], q[2], q[3], o2 ? "good" : "WRONG"); glBindFramebuffer(GL_FRAMEBUFFER, 0); }
    return 0; }
