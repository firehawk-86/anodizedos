# AnodizedOS

A modern desktop system for the Power Mac G5, iMac G5 and Xserve G5. Built on Debian Ports `ppc64` (big-endian) with a patched kernel and X server.

**Status: test version.** Runs from a USB stick and installed on a disk, on a real Power Mac G5 (dual-core 2.0) with a Radeon X1900, with 3D. Also started on the same Mac with the GeForce 6600 LE that Apple put in it: desktop with 3D and films without tearing (slower than the X1900).

## What you get
Anode (a web browser), LibreOffice, VLC, mpv, GIMP, a macOS-style desktop with light and dark mode, NFS and SMB, an installer with 15 languages (AnodizedOS's own windows are in English and Dutch).

## Start
Write the stick image to a USB stick of 4 GB or more, or burn the ISO to a DVD. From a stick: hold **Cmd+Option+O+F** while the Mac starts, until a white screen with text appears, and type `boot ud:2,\\:tbxi`. From a DVD: hold **C** (not tried on a real Mac yet). The screen with disks (**Option**) may work too, but on the G5 this was tested on it does not list the stick.
Start with the first menu line. If the screen stays black: restart and choose *Safe graphics*.

## Radeon X1800/X1900 cards
The Mac versions of these cards have no tables that the Linux driver can read. For the X1900 (PCI number 1002:7244) AnodizedOS brings its own free ones, so 3D works at once (`src/vrijbios` in the source). Another card of this family works in full colour without 3D, until you choose the BIOS file of a PC card with the same chip in the window *Graphics Card*. A file you choose always comes first. Nothing is ever written to the card. Boot option `anodizedos.bios=none` leaves our file out, `=free` prefers it.

## Changes compared with Debian
- `src/patch_ofdrm.py`: correct colours on R5xx cards with the firmware framebuffer (32-bit instead of 8-bit).
- `src/patch_radeon.py`: read the BIOS image from a file, leave the screen alone when there is none, and correct byte order for plain screen buffers on R5xx.
- `src/patch_xserver.py`: GLX visuals get the right colour order on big-endian (Mesa reports the masks reversed), so OpenGL programs and rofi draw instead of showing an empty window; no crash on windows whose visual RENDER does not know.
- **Anode** is built from Mozilla's Firefox 153 ESR with changes for this Mac. It has a name of its own because Mozilla allows its name and logo only on unchanged builds. Mozilla has no part in it. Mozilla and Firefox are trademarks of the Mozilla Foundation. Licence: MPL 2.0.
- `src/bureau/xfwm4-focus.patch`: new windows get the focus. xfwm4 read the time a window carries as 0 on this processor, so a browser started from the dock could not be typed in until it was clicked.
- `sws-allow-zimg=no` for mpv, and software drawing for GTK 4 and WebKit.

## After an update of GRUB
Run `sudo anodizedos-opstart /dev/sdX2 ROOT-UUID` to rewrite the start partition. It erases that small partition only.

## Build
`container/Containerfile`, `src/kbuild.sh`, `rootfs/build-rootfs.sh`, then `./build-all.sh openbaar`. `overlay-prive/` belongs to one owner and is never part of a public build.

## Licences
Own scripts, logo and wallpapers: MIT / CC0. WhiteSur theme: MIT, WhiteSur icons: GPL-3. Kernel patch: GPL-2. Packages: their Debian licences. The whole list with every source: `LICENSES.md` in this folder. Kanagawa (Hokusai) and the Kittelsen paintings are public domain.
