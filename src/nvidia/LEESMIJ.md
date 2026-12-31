# NVIDIA GeForce 6600 LE (NV43) on the G5: patches and test, 2026-12-25

Nothing here has run on a Mac yet. Kernel patches: `src/kernel-nvidia.sh` builds them into a package without compiler warnings. Script patches: start script run in a made-up folder tree. Mesa patches: only checked that they apply. After an outside review (2026-12-25) kernel 0001-0003 and `scripts/anodizedos-gpu` were repaired.

## What each patch is for
| File | Why | Needed for |
|---|---|---|
| `kernel/0001-ofdrm-address-of-nested-display-nodes` | today ofdrm finds no memory for the display node of an NVIDIA card, so there is probably no firmware screen at all: black until nouveau loads, and no safe graphics. The firmware's address is accepted only if every page to be mapped is inside the card's own memory | safe graphics |
| `kernel/0002-ofdrm-colours-on-8-bit-screens` | the firmware leaves 8 bits per pixel; ofdrm cannot show 32-bit programs on that, so X cannot start. The firmware loads a fixed palette; only if it took every colour (property `linux,fixed-palette` on the display node) does ofdrm offer 32-bit pictures | safe graphics |
| `kernel/0003-nouveau-big-endian-sync` | the card waits for itself forever on big-endian (seen on NV34). The wait of about 2 s for a full command ring is for NV3x only | 3D, compositor |
| `kernel/0004-nouveau-relocations-after-failure` | wrong addresses after an interrupted wait | 3D |
| `mesa/0001-nv30-pushbuf-space` | crash in every textured 3D program, reported for this Mac and card | 3D |
| `mesa/0002-nv30-big-endian-l8a8` | transparent white shows as black (seen on NV34) | 3D |
| `mesa/0003-nv30-big-endian-blit-program` | a picture that Mesa moves inside the card came out empty: Doom 3 had no light, the level was black (GeForce 6600 in a Quad, 2026-12-30; own work) | 3D |
| `mesa/0004-nv30-big-endian-fence-value` | the counter with which the card reports how far it is was read with two bytes swapped, so memory was given out again too early: walls and doors in Doom 3 in the colour of another light, or black, and flickering (GeForce 6600 in a Quad, 2026-12-30; own work) | 3D |
| `mesa/0005-nv30-fragment-program-reference` | a program that is bound again before a draw was no longer marked as in use; found by reading, goes with 0004 (own work) | 3D |
| `mesa/0006-nv30-target-size-and-address` | with a full memory the card could stop, and the whole desktop with it (LIMIT_ZETA in the log): a copy or a clear set a new size while the old depth buffer was still in place (same Mac, seen twice with Doom 3 in a large window; own work) | 3D |
| `mesa/0007-nv30-big-endian-clear-colour` | clearing a picture of 16 bits per pixel gave a wrong colour (same Mac; own work) | 3D |
| `mesa/0008-nv30-big-endian-vertex-fetch` | the processor copied every vertex; now the card fetches them itself (idea and first version: G4 Linux; index buffers and NV40 measured here) | speed |
| `mesa/0009-nv30-tiled-render-targets` | large pictures in the card's own tile order: fills almost twice as fast (own work). No depth compression: that gave a wrong picture | speed |
| `mesa/0010-nv30-second-thread` | lets Mesa use the second processor (glthread); on for OpenArena through `overlay/usr/local/share/drirc.d/50-anodizedos.conf` (our libraries look in /usr/local/share, Debian's Mesa in /usr/share), Doom 3 asks for it itself | speed |
| `mesa/0011-no-crash-without-memory` | two crashes when a buffer does not fit any more; found by reading (own work) | 3D |
| `mesa/0012-swap-in-the-second-thread` | the game no longer waits until its picture is finished before it starts on the next one (own work) | speed |
| `mesa/0013-thread-on-another-processor` | keeps game and driver on different processors; with one processor there is no second thread (own work) | speed |
| `mesa/0014-nv30-skip-unchanged-textures` | a texture that stays the same is not set up again for every drawing; marks the units itself where that is needed (another program has drawn, a state is deleted) | speed |
| `mesa/0015-black-window-buffers` | a game in a lower resolution than the screen showed old video memory around its picture; a new window buffer is filled with black now (own work, seen by the owner with OpenArena 1024x768 on 1920x1200) | 3D |
| `mesa/0016-nv30-clear-the-whole-buffer` | goes with 0015: a clear stopped at the clip of the last target, so a part of the window kept the old video memory (own work, seen good by the owner, same game) | 3D |
| `mesa/0017-nouveau-own-vblank-mode` | vblank_mode can be set per game for the GeForce alone (Mesa reads it for all cards at once); on for OpenArena in `50-anodizedos.conf`: full screen on the 6600 30 even pictures per second instead of 16 uneven ones with a seam. Works only when the game starts by its full path, as Debian's openarena does (ioquake3 cuts its own name off argv[0]) | speed |
| `../mesa/glthread-overlap.patch` | the ATI library had it already: room for a whole frame in the queue, buffers in pieces; this gives Doom 3 most of its gain | speed |
| `scripts/anodizedos-gpu` | names the X driver (nouveau, EXA, DRI2), `anodizedos.x=noaccel` works, and when a driver (radeon too) fails after the firmware screen is gone, the next start is the safe one | all |
| `scripts/anodizedos-sessie` | window manager without OpenGL on nouveau | desktop |
| `scripts/anodizedos-rapport`, `scripts/grub` | card registers in the report; menu line "No acceleration, full colour" | handy |
| `scripts/mesa-bouw` | `mesa-licht.sh nv30` builds a second small library with the Mesa patches; the ATI one stays as it is | 3D |

## Applying (from the project folder)
Kernel: `JOBS=4 src/kernel-nvidia.sh` puts the four patches on a copy (`build/linux-nvidia`) and makes `build/kernel-nvidia/linux-image-...anodizedos4_ppc64.deb`. Run it again after a change in a patch.

    for p in src/nvidia/scripts/*.patch; do patch -p1 < $p; done
Then `src/mesa-licht.sh nv30` in the build container, and a new image with that kernel.

## The X1900 with this kernel
- Same route as before: ofdrm switches it to 32 bits itself. The palette is not loaded for ATI R5xx (PCI ids 7100-77ff), so no extra firmware calls, and "Firmware graphics in 256 colours" stays as it was (by the code: text, no X).
- Other ATI cards that the firmware leaves in 8 bits do get the palette: 240 firmware calls per screen, time not measured.
- Still start it once with the X1900 before the NVIDIA card goes in: it is a new kernel.

## Two cards in one Mac
ATI wins: with an ATI and an NVIDIA card present, `anodizedos-gpu` sets up radeon only and nouveau stays unloaded (blacklisted). That is a choice, not a fault: this Mac has one x16 slot. For the NVIDIA test the X1900 comes out.

## Boot options
- `anodizedos.gpu=safe`: firmware screen. `anodizedos.x=noaccel` (after the script patch) or `nouveau.noaccel=1` (works in today's image too): full colour, the card draws nothing itself.
- `nouveau.debug=bios=debug,therm=debug`: where the BIOS came from, which sensor and fan control.
- `nouveau.config=NvPowerChecks=0`: only if the log says "GPU is missing power". `nouveau.config=NvPCIE=0`: another way of address translation, only for DMA errors.
- `video=TV-1:d`: if a television shows up that is not there. `nouveau.nv17_gpu_sync=1`: undoes kernel 0003.
- Do not write to `pstate` (clock speeds): not supported for this BIOS type.

## Left out on purpose
- (G4 Linux Mesa 0001, vertices fetched by the card, was on this list until 2026-12-30; it is `mesa/0008` now. Mesa issue 8187 reports wrong pictures that way on a 7800 GT in a G5: that card is still untested.)
- Their X driver patches: not needed so far. DRI3 works on the real card without them (see below).
- 32 bits per pixel on the firmware screen, as patch_ofdrm.py does for the X1900: possible on NV4x, but it cannot be tested without the card.

## The tested card (photo of the back, 2026-12-25)
- NVIDIA model A386, Apple 630-7132 and 631-0064: the card Apple put in this Mac, not a PC card with other firmware.
- Memory chips Hynix HY5DU281622ETP-5: plain DDR, 128 Mbit and 16 bits each, 200 MHz. Four on the back; with four more on the front that is 128 MB on 128 bits, some 6 GB/s against 38 GB/s of the X1900 at its present clock. So expect the desktop with 3D to be much slower than on the X1900; measure before switching glamor on.

## Sources
- Same Mac, same card, full log (kernel 5.9.12 works, 5.10.2 works): bugzilla.kernel.org 210517. BIOS 05.43.02.75.00, 128 MB, two DVI-I, firmware screen 8 bits on NVDA,Display-B.
- 3D crash on PowerMac11,2 + 6600 LE: gitlab.freedesktop.org/mesa/mesa issue 15610, fix in merge request 47779. Glamor on big-endian: issue 12468. Vertices: issue 8187. Old colour faults in 3D: issue 1116.
- X lock-ups with GDM, SDDM and Plasma on a 6600 LE, not with LightDM and Xfce: xorg/driver/xf86-video-nouveau issue 298. Temperature sensor of NV43: issue 224.
- Big-endian semaphores, palette, L8A8: github.com/G4-Linux/G4-Linux (GPL-2.0), commit tree 89a5e2b0.

## First run on the real card (2026-12-26, version 21 from the disk)
- Boot menu, 8-bit firmware screen (only grey steps dithered in the logo), nouveau, login and desktop at 1920x1200: all right at the first try, no error in the log. BIOS 05.43.02.75.00, 128 MB DDR1.
- With DRI2 every program fell back to softpipe: Mesa 26 has no DRI2 loader any more. `Option "DRI" "3"` gives NV43, OpenGL 2.1, accelerated. The script now writes that.
- Page flips have to be off (`Option "PageFlip" "false"`): `nouveau_present_flip_check` does not compare line lengths and the kernel's flip for these cards only sets the address, so a picture with 7680 bytes a line on a screen of 8192 gave stripes over the whole screen.
- Tearing: xfwm4 with `--vblank=xpresent` (works because of the line above), set by `/usr/local/bin/xfwm4`, since xfwm4 reads it only while it starts. The video part's own XV_SYNC_TO_VBLANK says 1 but does not help, not even on the full screen, so mpv must not skip the compositor (`x11-bypass-compositor=never`).
- mpv through `vo=xv` runs more smoothly than through 3D (seen on the real screen). H.264 1920x960, 24 pictures/s, 10 Mbit/s on the full screen: both processors 50% busy, Xorg 10%, xfwm4 2%, no tearing, no line in the kernel log.
- Vblank signals: 60 Hz on both screen parts.
- A little tearing was left: a program at normal priority woke more than 1 ms after the start of the picture in 3 of 480 (nice -11: 41 of 480, real time: 0 of 480). `anodizedos-voorrang` gives X real-time priority 5; after that no more tearing was seen.
- Cathode, YouTube 1080p 24 pictures/s on the full screen: 24.0 pictures/s, 0 gaps in 14 s (`tests/beelden.py`), both processors 48% busy. 720p: 18%.
- Still seen: a tear in the middle of the full screen in Cathode (720p enlarged to 1920x1200), the same with both ways of enlarging. Probably the card itself is late (enlarge, build the desktop, copy); priority for X does not help against that. X1900: flips, no tears.
- Cause of the stripes, read in the kernel: `nv04_crtc_page_flip` keeps `pitches[0]` but `nv04_flip_complete` only writes the start address (`nv_set_crtc_base`). First try: write the line length (CR 0x13, 0x19 and 0x42, as `nv04_crtc_do_mode_set_base` does) when it differs. Screen 8192, window pictures 7680 bytes a line. Look at tiling too.
- **Flips repaired and seen on the card (2026-12-26, 23:36): `kernel/0005`.** No stripes, no tearing any more on the real screen (Cathode, 1080p on the full screen: 24.0 pictures/s, 0 gaps, longest 47 ms, both processors 47% busy, no error in the log). The start script leaves page flips on when the kernel shows `flip_pitch`.
- **Flickering top bar repaired and seen on the card (2026-12-26, 23:50): `xserver-present.patch`, `bouw-nouveau.sh`.** With page flips on, the see-through top bar flickered while any program was starting: the X driver swapped the picture without sending its last drawing commands first, and the bar is drawn last. Own package xserver-xorg-video-nouveau 1:1.0.18-1+poweros1. Never build it with bindnow (X could not load it).
- Trial scripts for a real Mac: `tests/flip-g5.sh` (kernel part, restart) and `tests/nouveau-g5.sh` (X part, log out).

## Five more kernel repairs (31 December 2026, for 1.1.32, kernel anodizedos7)
Found and tested on the Quad with a GeForce 6600: 360 of 360 rounds of starting and killing 3D programs, no error of the card. Not tested on another GeForce. The numbers have gaps: 0011, 0012 and 0014 were tried and refused.

| File | What went wrong without it |
|---|---|
| `kernel/0010-nouveau-fifo-lock-in-the-interrupt` | the whole desktop stood still for good after a 3D program was killed: an interrupt put the switch between programs back to off |
| `kernel/0013-nouveau-align-the-graphics-context` | the same when a 3D program started while another one was still closing: the card read its state 8 bytes off |
| `kernel/0015-nouveau-keep-the-channel-time-out` | a game hardly let the desktop through: 4 new pictures per second instead of 13 |
| `kernel/0016-nouveau-smaller-sizes-on-dvi` | a monitor that lists only its own size gave no smaller ones, so a full-screen game sat in a corner. The card enlarges them now, in the right proportion. For every GeForce before the 8 series on a digital screen. 640x480 is still missing |
| `kernel/0017-nouveau-forget-the-saved-cache` | a new program first ran what was left of the one before it (hundreds of CACHE_ERRORs). Belongs to 0015: never take that one alone |

## Three more repairs in the X driver (31 December 2026, for 1.1.32, package +poweros2)
Tested on the Quad with a GeForce 6600, one screen; `bouw-nouveau.sh` puts them on after `xserver-present.patch`, in this order.

| File | What went wrong without it |
|---|---|
| `nouveau-stand-aan` | after another screen size a synchronised picture came once per second, until the next login |
| `nouveau-altijd-antwoord` | the desktop stayed black or stood still after a full-screen program or the screensaver. With need_modeset in it: without that the screen stayed black after it had been off to save energy (3 of 3) |
| `nouveau-monitor-een-keer` | the whole desktop stood still for 6 s after another screen size: the monitor was read again 94 times |
