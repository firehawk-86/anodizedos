# Building AnodizedOS

A modern desktop system for the Power Mac G5, iMac G5 and Xserve G5. Built on Debian Ports `ppc64` (big-endian) with a patched kernel and X server.

**Status: test version.** Runs from a USB stick and installed on a disk, both on a real Power Mac G5 (dual-core 2.0) with a Radeon X1900, with 3D. Also started on the same Mac with the GeForce 6600 LE that Apple put in it: desktop with 3D and films without tearing (slower than the X1900).

## What you get
Anode (a web browser built from Firefox 153), LibreOffice, VLC, mpv, GIMP, Gapless (music), a window to add programs and install updates, a macOS-style desktop with light and dark mode, NFS and SMB, an installer with 15 languages (AnodizedOS's own windows are in English and Dutch).

## Start
Write the stick image to a USB stick of 4 GB or more, or burn the ISO to a DVD. From a stick: hold **Cmd+Option+O+F** while the Mac starts, until a white screen with text appears, and type `boot ud:2,\\:tbxi`. From a DVD: hold **C** (not tried on a real Mac yet). The screen with disks (**Option**) may work too, but on the G5 this was tested on it does not list the stick.
Start with the first menu line. If the screen stays black: restart and choose *Safe graphics*.

## Radeon X1800/X1900 cards
The Mac versions of these cards have no tables that the Linux driver can read. For the X1900 (PCI number 1002:7244) AnodizedOS brings its own free ones, so 3D works at once (`src/vrijbios` in the source). Another card of this family works in full colour without 3D, until you choose the BIOS file of a PC card with the same chip in the window *Graphics Card*. A file you choose always comes first. Nothing is ever written to the card. Boot option `anodizedos.bios=none` leaves our file out, `=free` prefers it.

## Changes compared with Debian
- **The kernel** (7.3.11-anodizedos8): `src/kernel-bron.sh FOLDER` makes its source from nothing: the original of kernel.org, `src/kernel-g5.patch` (our changes up to version 7.3.10 in one file), the patches that came after it (`src/kernel-*.patch`, `src/nvidia/kernel/`) in the right order, and the settings `src/kernel-g5.config`. `tests/kernelbron.sh` checks that this is exactly the folder we built from. `src/kernel-bij.sh OLD NEW` brings the next small version and makes the package.
- **Anode**, our build of **Firefox 153.9 ESR**, with a JIT compiler for JavaScript and WebAssembly: Mozilla's source + the big-endian patches of github.com/runlevel5/firefox-ppc64 (`build/ff153/patches`) + ours in `src/ff153-eigen.patch` (colours, Safe Browsing lists, H.264 for streams, round window buttons, start-up). `src/ff153-patch.sh` makes the source folder, `src/ff153-cross.sh configure|build|package` builds it, `src/ff153-pack.sh` makes the package. After every change there: `src/ff153-bewaar.sh FILE`. The package in the image is trained with a recording of real use on the G5 (profile guided optimisation): `src/ff153-pgo.sh src bouw pak`, about 30 minutes, needs `build/ff153pgo/profiel.tar.xz`; pages are built 27 to 31% faster than without it.
- Start profile for Firefox in `overlay/etc/skel` (uBlock with its lists, Dutch language pack, start caches): it belongs to one Firefox build, so run `tests/skel153.sh alles` after every build. The first start then costs hardly more than a later one.
- `src/g5yuv.h`: turns video pictures into screen colours 16 pixels at a time with AltiVec, for Firefox's software drawing. Check: `tests/g5yuv-proef.cc`.
- **Faster drawing in Firefox** (SWGL, all in `src/ff153-eigen.patch`): AltiVec for blending and copying rows (`g5span.h`, `Swizzle.cpp`), rounded corners computed per row instead of per 4 pixels (`ps_quad_mask.glsl`), shadows that skip their empty middle, the next row fetched ahead, and row endings drawn with the same fast code. This is what made videos on busy pages lose pictures: the page around the video, not the decoder. Checks: `src/swgl-proef/` (stand-alone tests for a pc and a G5, old code against new) and `tests/vlak.sh OLD NEW 1 2 3` (whole pages, pixel by pixel). Measure a real page with `tests/ytkijk-g5.py`.
- `src/userContent.css` (in the start profile of Firefox): YouTube without its "Ambient mode", the glow around the video in the dark theme. Measured on the G5: 34 to 39% of the pictures lost with the glow, 3 to 4% without. The file says how to get it back.
- `src/bureau/`: dock, GTK and GLib made lighter for the G5 (patches + build scripts), and a theme without rules for programs that are not in the image. Moving over the dock costs 29% of a processor instead of 78%; Settings and Terminal open a quarter faster. These packages are not held back: a later update by Debian may replace them.
- `src/patch_voorrang.py` with `overlay/etc/security/limits.d/90-poweros.conf`: the threads of Firefox that draw and that play video go a little before the page's own JavaScript (nice -3).
- No screen standby (`05-anodizedos-scherm.conf`, `xfce4-power-manager.xml`): on an X1900 the picture did not come back after it and the desktop hung. `src/patch_schermuit.py` (in the kernel since `build/kernel-schermuit`) repairs the cause; the settings stay until that is proven on a real G5.
- `src/patch_3d.py`: starts the 3D part of a Mac X1900 (the Mac firmware never does).
- `src/ffmpeg9-g5.sh`, `src/powervlc/`: video libraries with AltiVec for mpv and VLC: three patches of our own (`src/powervlc/ffmpeg-poweros-000*`), a recording of real decoding for the H.264 files (`src/ffmpeg-train.sh`), and four decoding threads in both players. `src/balk/`: the bar that changes its background with a double click.
- `src/patch_ofdrm.py`: correct colours on R5xx cards with the firmware framebuffer (32-bit instead of 8-bit).
- `src/patch_radeon.py`: read the BIOS image from a file, leave the screen alone when there is none, and correct byte order for plain screen buffers on R5xx.
- `src/patch_xserver.py`: GLX visuals get the right colour order on big-endian (Mesa reports the masks reversed), so OpenGL programs and rofi draw instead of showing an empty window; no crash on windows whose visual RENDER does not know.
- How that kernel came about, oldest first: `src/kernel-snel.sh` (without parts a G5 has no use for, and more room for small files read from the stick), `src/kernel-schermuit.sh`, `src/kernel-naam.sh` (the new name), `src/kernel-vlot.sh` (faster start, repairs for cards), then `src/kernel-bij.sh`. You do not need these to build it: `src/kernel-bron.sh` holds the result.
- `rootfs/start-klaar.sh`: faster start from the stick: the live user's home folder, font caches and console settings are ready in the image, and the 1810 files of the start (`rootfs/start-volgorde.txt`) stand first on the stick and are read in one go (`anodizedos-vooruit.service`).
- `overlay/usr/local/sbin/anodizedos-voorladen`: reads the live system from the stick into memory once the desktop is up.
- **Programs and Updates** (`overlay/usr/local/bin/anodizedos-programmas`): recommended programs, everything else through the search field, and one button for updates. The work is done by a small root helper (`overlay/usr/local/sbin/anodizedos-pakket`) that refuses to remove what the desktop, the network or the start needs, and looks at the free space first. The list is `overlay/usr/share/anodizedos/programmas.tsv`; try every program on it with `tests/programmas/allemaal-pc.sh VM` (installs, opens and photographs each one in the emulator).
- `rootfs/thema-uitpakken.py`: the GTK 4 theme as plain files. Packed, it was lost when a program asked for dark itself, and libadwaita could not read it.
- `overlay/etc/environment.d/50-games.conf`: programs started over D-Bus find `/usr/games` (Chess had no opponent without it).
- `src/bureau/xfwm4-focus.patch`: new windows get the focus. xfwm4 read the time a window carries as 0 on this processor, so a browser started from the dock could not be typed in until it was clicked.
- `sws-allow-zimg=no` for mpv, and software drawing for GTK 4 and WebKit.

## After an update of GRUB
Run `sudo anodizedos-opstart /dev/sdX2 ROOT-UUID` to rewrite the start partition. It erases that small partition only.

## Look
The browser carries a name and logo of its own, because Mozilla does not allow a changed Firefox to be spread under theirs: `src/anode/` (`maak.py` makes the pictures and texts, `zet.py` puts them into the source, `pakket.sh` into the package). File names, the package name and the user agent stay `firefox`.
The boot menu is `overlay/usr/share/anodizedos/opstartmenu/`, drawn by `ontwerp-anodizedos/grub/maak.py`; `anodizedos-grubkern` packs it inside `grub.elf`, because the firmware of the G5 reads slowly and looks up every file. Whole test: `ontwerp-anodizedos/grub/ronde.sh`.
Logo, icons, wallpapers, boot screen and terminal logo come from `ontwerp-anodizedos/` (its README tells how and why, `STIJL.md` is the short version). `ontwerp-anodizedos/inbouwen.sh` makes them again and puts them in `overlay/` and `build/themeout/`. `src/bureau/thema/kleur.py` gives the window theme its blue, `rootfs/apple-weg.py` takes the pictures that copy Apple's own marks out of the WhiteSur icons while building.

## The old name
This system was called PowerOS until 2026-12-24 (git tag `powermac-poweros-1.0`). Some internal names keep it, because they are built into packages: package versions `+poweros1`, `/usr/lib/poweros-video`, `limits.d/90-poweros.conf`, the Firefox profile folder `poweros.default`, the container images `localhost/poweros-*`. The extra layers on a stick stay `poweros-update/firefox/kernel.squashfs` for another reason: live-boot stacks the files in `/live` by name, and `anodizedos-update` would come before `filesystem.squashfs`, so under it.

## Build
`container/Containerfile`, `src/kbuild.sh`, `rootfs/build-rootfs.sh`, then `./build-all.sh openbaar`. `overlay-prive/` belongs to one owner and is never part of a public build.

## Licences
Own scripts, logo and wallpapers: MIT / CC0. WhiteSur theme: MIT, WhiteSur icons: GPL-3. Kernel patch: GPL-2. Packages: their Debian licences. Kanagawa (Hokusai) and the Kittelsen paintings are public domain.

## What is not in this repository
What can be downloaded or made again: the kernel source (`src/kernel-bron.sh FOLDER`), the packages, the emulator disks and the themes of github.com/vinceliuice (WhiteSur-cursors e190baf, WhiteSur-gtk-theme d578265, WhiteSur-icon-theme 73d8040). Scripts expect the project in `~/Work/poweros`.
