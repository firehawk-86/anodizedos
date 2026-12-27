/* SPDX-License-Identifier: MIT */
/* Just enough of the X server to compile the original radeonhd files. */
#ifndef XF86_STUB_H
#define XF86_STUB_H
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <math.h>
#include <unistd.h>

typedef uint8_t CARD8; typedef uint16_t CARD16; typedef uint32_t CARD32;
typedef int Bool; typedef void *pointer;
#define TRUE 1
#define FALSE 0
#define NORETURN __attribute__((noreturn))
#define XSERVER_LIBPCIACCESS 1
struct pci_device { int domain, bus, dev, func; uint16_t vendor_id, device_id; };
typedef void *EntityInfoPtr; typedef void *CloseScreenProcPtr;
typedef struct { int token; } OptionInfoRec, *OptionInfoPtr;
typedef int OptFreqUnits;
typedef int ModeStatus;
enum { MODE_OK = 0, MODE_CLOCK_LOW, MODE_CLOCK_HIGH, MODE_BAD, MODE_BAD_HVALUE, MODE_BAD_VVALUE,
	MODE_HBLANK_WIDE, MODE_VBLANK_WIDE, MODE_HSYNC_WIDE, MODE_VSYNC_WIDE, MODE_H_ILLEGAL, MODE_V_ILLEGAL,
	MODE_MEM_VIRT, MODE_NO_INTERLACE, MODE_VIRTUAL_X, MODE_VIRTUAL_Y, MODE_ERROR = -1 };
typedef struct { unsigned char red, green, blue; } LOCO;
typedef struct _DisplayModeRec {
	struct _DisplayModeRec *prev, *next;
	char *name;
	int status, type;
	int Clock, HDisplay, HSyncStart, HSyncEnd, HTotal, HSkew;
	int VDisplay, VSyncStart, VSyncEnd, VTotal, VScan;
	int Flags;
	int ClockIndex, SynthClock;
	int CrtcHDisplay, CrtcHBlankStart, CrtcHSyncStart, CrtcHSyncEnd, CrtcHBlankEnd, CrtcHTotal, CrtcHSkew, CrtcHAdjusted;
	int CrtcVDisplay, CrtcVBlankStart, CrtcVSyncStart, CrtcVSyncEnd, CrtcVBlankEnd, CrtcVTotal, CrtcVAdjusted;
	float HSync, VRefresh;
} DisplayModeRec, *DisplayModePtr;
/* xf86str.h */
#define V_PHSYNC 0x0001
#define V_NHSYNC 0x0002
#define V_PVSYNC 0x0004
#define V_NVSYNC 0x0008
#define V_INTERLACE 0x0010
#define V_DBLSCAN 0x0020
typedef struct { int scrnIndex, bitsPerPixel; void *driverPrivate; } ScrnInfoRec, *ScrnInfoPtr;
extern ScrnInfoPtr *xf86Screens;
typedef enum { X_INFO, X_WARNING, X_ERROR, X_PROBED, X_CONFIG, X_DEFAULT, X_NONE } MessageType;
extern int kstub_verbose;
#define xf86DrvMsg(s, t, ...) do { if (kstub_verbose) printf("rhd: " __VA_ARGS__); } while (0)
#define xf86DrvMsgVerb(s, t, v, ...) do { } while (0)
#define xf86MsgVerb(t, v, ...) do { } while (0)
#define xf86Msg(t, ...) do { } while (0)
#define ErrorF(...) do { } while (0)
#define xnfcalloc(n, s) calloc(n, s)
#define xcalloc(n, s) calloc(n, s)
#define xalloc(n) malloc(n)
#define xfree(p) free(p)

uint32_t model_read(uint32_t reg);
void model_write(uint32_t reg, uint32_t val);
void model_delay(unsigned int us);
#define MMIO_IN32(base, off) model_read(off)
#define MMIO_OUT32(base, off, val) model_write(off, val)
#undef usleep
#define usleep(n) model_delay(n)
#define xf86usleep(n) model_delay(n)
#endif
