/* mpv-venster.so: mpv opens its window in one piece. Loaded by /usr/local/bin/mpv only.
 *
 * mpv makes a hidden window of 320x200, starts OpenGL in it, gives it the size of the film and shows it. Mesa keeps the
 * old size until the first picture has been handed over, so that picture is a black block of 320x200 in the corner, and
 * until then the window shows whatever is behind it. Here: just before the window is shown it gets a black background,
 * and one empty picture is handed over while nobody can see it. After that Mesa knows the right size.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>

typedef struct _XDisplay Display;
typedef unsigned long Window;

__attribute__((constructor)) static void start(void) { unsetenv("LD_PRELOAD"); }   /* not for the programs mpv starts */

int XMapWindow(Display *d, Window w)
{
    static int (*map)(Display *, Window);
    static int done;
    if (!map) map = (int (*)(Display *, Window))dlsym(RTLD_NEXT, "XMapWindow");
    if (!done) {
        done = 1;
        int (*background)(Display *, Window, unsigned long) = (int (*)(Display *, Window, unsigned long))dlsym(RTLD_DEFAULT, "XSetWindowBackground");
        int (*sync)(Display *, int) = (int (*)(Display *, int))dlsym(RTLD_DEFAULT, "XSync");
        void *(*display)(void) = (void *(*)(void))dlsym(RTLD_DEFAULT, "eglGetCurrentDisplay");
        void *(*surface)(int) = (void *(*)(int))dlsym(RTLD_DEFAULT, "eglGetCurrentSurface");
        unsigned (*swap)(void *, void *) = (unsigned (*)(void *, void *))dlsym(RTLD_DEFAULT, "eglSwapBuffers");
        if (background) background(d, w, 0);
        if (sync) sync(d, 0);                                    /* the new size has reached the X server */
        if (display && surface && swap) {
            void *s = surface(0x3059);                           /* EGL_DRAW */
            if (s) swap(display(), s);
        }
    }
    return map ? map(d, w) : 0;
}
