/*
 * ffkleur: correct colours for Firefox on big-endian X11.
 *
 * Firefox's software renderer always writes pixels as the bytes B,G,R,A.
 * A big-endian X server expects A,R,G,B, so red shows as cyan. This library
 * is preloaded and sits between libxul and the X libraries:
 *  - MIT-SHM: the server gets a second segment, filled with swapped pixels,
 *    only for the rectangles Firefox is about to draw (AltiVec);
 *  - XPutImage: the image is marked as little-endian, Xlib then swaps it.
 * Calls from anything other than libxul (GTK, cairo) pass through untouched.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <X11/Xlib.h>
#include <xcb/shm.h>
#include <xcb/xcb.h>
#ifdef __ALTIVEC__
#include <altivec.h>
#endif

#define REAL(f) ({ static __typeof__(&f) p; if (!p) p = (__typeof__(&f))dlsym(RTLD_NEXT, #f); p; })
#define FROM_XUL() from_xul(__builtin_return_address(0))
#define NSEG 128
#define NRECT 64

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static struct seg { xcb_shm_seg_t id; const uint8_t *src; uint8_t *dst; size_t size; } segs[NSEG];
static xcb_gcontext_t clip_gc;
static int nclip = -1;
static xcb_rectangle_t clip[NRECT];

static int from_xul(void *ra)
{
	Dl_info i;
	return dladdr(ra, &i) && i.dli_fname && strstr(i.dli_fname, "libxul.so");
}

/* src and dst have the same offset inside page-aligned segments */
static void swap_row(uint32_t *d, const uint32_t *s, size_t n)
{
#ifdef __ALTIVEC__
	const vector unsigned char rev = {3,2,1,0, 7,6,5,4, 11,10,9,8, 15,14,13,12};
	while (n && ((uintptr_t)d & 15)) { *d++ = __builtin_bswap32(*s++); n--; }
	for (; n >= 16; n -= 16, d += 16, s += 16) {
		vector unsigned char a = vec_ld(0, (const unsigned char *)s), b = vec_ld(16, (const unsigned char *)s);
		vector unsigned char c = vec_ld(32, (const unsigned char *)s), e = vec_ld(48, (const unsigned char *)s);
		__builtin_prefetch(s + 96);
		vec_st(vec_perm(a, a, rev), 0, (unsigned char *)d);
		vec_st(vec_perm(b, b, rev), 16, (unsigned char *)d);
		vec_st(vec_perm(c, c, rev), 32, (unsigned char *)d);
		vec_st(vec_perm(e, e, rev), 48, (unsigned char *)d);
	}
#endif
	while (n--) *d++ = __builtin_bswap32(*s++);
}

static struct seg *find(xcb_shm_seg_t id)
{
	for (int i = 0; i < NSEG; i++) if (segs[i].id == id) return &segs[i];
	return NULL;
}

xcb_shm_query_version_reply_t *xcb_shm_query_version_reply(xcb_connection_t *c, xcb_shm_query_version_cookie_t k, xcb_generic_error_t **e)
{
	xcb_shm_query_version_reply_t *r = REAL(xcb_shm_query_version_reply)(c, k, e);
	if (r && FROM_XUL()) r->shared_pixmaps = 0; /* always go through put_image */
	return r;
}

xcb_void_cookie_t xcb_shm_attach_checked(xcb_connection_t *c, xcb_shm_seg_t seg, uint32_t shmid, uint8_t ro)
{
	if (FROM_XUL()) {
		struct shmid_ds ds; struct seg *s; void *src, *dst; int id;
		pthread_mutex_lock(&lock);
		s = find(0);
		if (s && !shmctl(shmid, IPC_STAT, &ds) && (id = shmget(IPC_PRIVATE, ds.shm_segsz, IPC_CREAT | 0600)) != -1) {
			dst = shmat(id, NULL, 0); src = shmat(shmid, NULL, SHM_RDONLY); shmctl(id, IPC_RMID, NULL);
			if (dst != (void *)-1 && src != (void *)-1) { *s = (struct seg){ seg, src, dst, ds.shm_segsz }; shmid = id; }
			else { if (dst != (void *)-1) shmdt(dst); if (src != (void *)-1) shmdt(src); }
		}
		pthread_mutex_unlock(&lock);
	}
	return REAL(xcb_shm_attach_checked)(c, seg, shmid, ro);
}

xcb_void_cookie_t xcb_shm_detach_checked(xcb_connection_t *c, xcb_shm_seg_t seg)
{
	struct seg *s;
	pthread_mutex_lock(&lock);
	if (seg && (s = find(seg))) { shmdt(s->src); shmdt(s->dst); memset(s, 0, sizeof *s); }
	pthread_mutex_unlock(&lock);
	return REAL(xcb_shm_detach_checked)(c, seg);
}

xcb_void_cookie_t xcb_set_clip_rectangles(xcb_connection_t *c, uint8_t o, xcb_gcontext_t gc, int16_t x, int16_t y, uint32_t n, const xcb_rectangle_t *r)
{
	if (FROM_XUL()) {
		pthread_mutex_lock(&lock);
		clip_gc = gc; nclip = (n <= NRECT && !x && !y) ? (int)n : -1;
		if (nclip > 0) memcpy(clip, r, n * sizeof *r);
		pthread_mutex_unlock(&lock);
	}
	return REAL(xcb_set_clip_rectangles)(c, o, gc, x, y, n, r);
}

xcb_void_cookie_t xcb_shm_put_image(xcb_connection_t *c, xcb_drawable_t d, xcb_gcontext_t gc, uint16_t tw, uint16_t th, uint16_t sx, uint16_t sy, uint16_t sw, uint16_t sh, int16_t dx, int16_t dy, uint8_t depth, uint8_t fmt, uint8_t ev, xcb_shm_seg_t seg, uint32_t off)
{
	struct seg *s;
	pthread_mutex_lock(&lock);
	if (seg && (s = find(seg)) && depth >= 24 && off + (size_t)tw * th * 4 <= s->size) {
		xcb_rectangle_t all = { sx, sy, sw, sh }; const xcb_rectangle_t *r = &all; int n = 1;
		if (gc == clip_gc && nclip >= 0 && !sx && !sy && !dx && !dy) { r = clip; n = nclip; }
		for (int i = 0; i < n; i++) {
			int x0 = r[i].x < 0 ? 0 : r[i].x, y0 = r[i].y < 0 ? 0 : r[i].y, x1 = r[i].x + r[i].width, y1 = r[i].y + r[i].height;
			if (x1 > tw) x1 = tw;
			if (y1 > th) y1 = th;
			for (int y = y0; y < y1 && x0 < x1; y++) {
				size_t o = off + ((size_t)y * tw + x0) * 4;
				swap_row((uint32_t *)(s->dst + o), (const uint32_t *)(s->src + o), x1 - x0);
			}
		}
	}
	pthread_mutex_unlock(&lock);
	return REAL(xcb_shm_put_image)(c, d, gc, tw, th, sx, sy, sw, sh, dx, dy, depth, fmt, ev, seg, off);
}

int XPutImage(Display *dpy, Drawable d, GC gc, XImage *im, int sx, int sy, int dx, int dy, unsigned w, unsigned h)
{
	int r, order = im->byte_order;
	if (im->bits_per_pixel == 32 && FROM_XUL()) im->byte_order = LSBFirst;
	r = REAL(XPutImage)(dpy, d, gc, im, sx, sy, dx, dy, w, h);
	im->byte_order = order;
	return r;
}
