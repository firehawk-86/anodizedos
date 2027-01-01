# Licences and sources

AnodizedOS is a collection of programs, each under its own licence. On a running system the full texts are in `/usr/share/doc/PACKAGE/copyright` and `/usr/share/common-licenses/`.

## Our own work
| What | Licence |
|---|---|
| Scripts, windows, installer, tests | MIT ([LICENSE](LICENSE)) |
| Logo, icons drawn by us, wallpapers, start screens, the figures of the G5 family and their poster (see below) | CC0-1.0 |
| Free video BIOS for the Radeon X1900 (`src/vrijbios/`) | MIT ([its own notice](src/vrijbios/LICENSE)) |

## Programs we changed
Every change is in this repository; the original source is the version named in `SOURCES.txt`. Every release carries both next to the images: `PACKAGES.txt`, `SOURCES.txt` and the originals themselves in the `source-*.tar` files. Together that is the complete source of what we distribute.

| Program | Licence | Original | Our changes |
|---|---|---|---|
| Linux kernel 7.3.11 | GPL-2.0 | kernel.org | `src/kernel-*.patch`, `src/nvidia/kernel/*.patch`, build: `src/kernel-vlot.sh`, then `src/kernel-bij.sh` |
| Anode (Firefox 153.9 ESR) | MPL-2.0 | archive.mozilla.org, `releases/153.9.0esr/source` | `build/ff153/patches/`, `src/ff153-eigen.patch`, `src/anode/`, build: `src/ff153-pgo.sh` |
| X.Org server | MIT | deb.debian.org | `src/patch_xserver.py`, build: `src/xserver-pack.sh` |
| Mesa 26.3.3, r300, r600 and nouveau drivers | MIT | archive.mesa3d.org | `src/mesa/*.patch` (r300), `src/mesa/r600/*.patch` (r600, among them the big-endian repairs of Mesa's merge request 47722), `src/nvidia/mesa/*.patch` (nouveau), build: `src/mesa-licht.sh` |
| GTK 3, GLib | LGPL-2.1+ | deb.debian.org | `src/bureau/gtk-*.patch`, `src/bureau/glib-*.patch` |
| xfwm4 | GPL-2.0+ | deb.debian.org | `src/bureau/xfwm4-*.patch` |
| xfdesktop (wallpaper) | GPL-2.0+ | deb.debian.org | `src/bureau/xfdesktop-*.patch`, build: `src/bureau/bouw-xfdesktop.sh` |
| X driver for GeForce cards (xserver-xorg-video-nouveau) | MIT | deb.debian.org | `src/nvidia/xserver-present.patch` and `src/nvidia/nouveau-*.patch`, build: `src/nvidia/bouw-nouveau.sh` |
| btop | Apache-2.0 | deb.debian.org | `src/btop/btop-kaart.patch`, build: `src/btop/bouw-btop.sh` |
| Menus in the bar (xfce4-appmenu-plugin) | LGPL-3.0+ | deb.debian.org | `src/balk/appmenu-bureaublad.patch`, build: `src/balk/bouw-appmenu.sh` |
| Volume menu in the bar (xfce4-pulseaudio-plugin) | GPL-2.0+ | deb.debian.org | `src/balk/geluid-pictogram.patch`, build: `src/balk/bouw-geluid.sh` |
| Notices and the window of the volume and eject keys (xfce4-notifyd) | GPL-2.0 | deb.debian.org | `src/bureau/notifyd-*.patch`, build: `src/bureau/bouw-notifyd.sh` |
| Files (thunar) | GPL-2.0+ | deb.debian.org | `src/bureau/thunar-adresveld.patch`, build: `src/bureau/bouw-thunar.sh` |
| libXi (input library of X) | MIT | deb.debian.org | `src/bureau/libxi-loslaten.patch`, build: `src/bureau/bouw-libxi.sh` |
| pixman (drawing library) | MIT | deb.debian.org | `src/bureau/pixman-*.patch` (by the G4 Linux project), build: `src/bureau/bouw-pixman.sh` |
| VTE (the text part of the terminal) | LGPL-3+ | deb.debian.org | `src/bureau/vte-rijen.patch` (by the G4 Linux project), build: `src/bureau/bouw-vte.sh` |
| Plank | GPL-3.0+ | deb.debian.org | `src/bureau/plank-*.patch`, build: `src/bureau/bouw-plank.sh` |
| Atril | GPL-2.0+ | deb.debian.org | build options only: `src/bureau/bouw-atril.sh` |
| mpv | GPL-2.0+ | deb.debian.org | `src/patch_mpv.py`, build: `src/mpv-build.sh`; `src/mpv-venster/` (ours, MIT) |
| FFmpeg | GPL-2.0+ as built here | ffmpeg.org | `src/powervlc/*.patch`, build: `src/ffmpeg9-g5.sh` |
| Gapless | GPL-3.0+ | deb.debian.org | `src/gapless/*.patch`, build: `src/gapless/bouw.sh` |
| dhewm3 (Doom 3 engine, only in the package source) | GPL-3.0+ with id's extra terms | github.com/dhewm/dhewm3, 1.5.5 | `src/dhewm3-*.patch`, `src/doom3/` (ours, MIT), build: `src/dhewm3.sh`, `src/doom3/pakket.sh`. No game data: the user fetches the demo from a public mirror under id Software's own licence |
| Audacity (only in the package source) | GPL-3.0 | Debian source package audacity 3.7.8+dfsg-1, github.com/audacity/audacity | `src/audacity/*.patch` (projects, export and start on a big-endian processor, less drawing while playing), build: `src/audacity/bouw.sh` |
| Tailscale (only in the package source) | BSD-3-Clause | github.com/tailscale, 1.106.7, built with Go 1.27.5 (BSD-3-Clause) | `src/tailscale/patches/`; the item in the bar and the package `src/tailscale/balk/`, `src/tailscale/pakket/` (ours, MIT), build: `src/tailscale/*.sh`. The licences of all its parts are in the package |
| WhiteSur theme and icons (Vince Liuice) | MIT, GPL-3.0 | github.com/vinceliuice | `rootfs/`, `ontwerp-anodizedos/` |

The big-endian browser patches come from runlevel5/firefox-ppc64, most AltiVec video patches from Olsro/powervlc, some NVIDIA repairs, the faster drawing (pixman) and a repair of the terminal from the G4 Linux project. Thank you.

The weather in the bar is data from [Open-Meteo.com](https://open-meteo.com/) under CC BY 4.0. It is asked only when you switch the weather on, and then gets the position of the town you chose.

## Everything else
Unchanged packages from Debian Ports (`ppc64`, sid). Their exact versions are in `PACKAGES.txt` with each release; their source is in the `source-*.tar` files of the same release, as Debian published it. Debian also keeps every version at snapshot.debian.org.

## Microcode for the Radeon
`R300_cp.bin`, `R420_cp.bin` and `R520_cp.bin` in `/usr/lib/firmware/radeon/`, unchanged from linux-firmware (`WHENCE`: MIT). Copyright 2007-2009 Advanced Micro Devices, Inc. The conditions are the same as those of our own MIT text in [LICENSE](LICENSE), with AMD as the holder.

`JUNIPER_pfp.bin`, `JUNIPER_me.bin`, `JUNIPER_rlc.bin`, `JUNIPER_smc.bin` and `CYPRESS_uvd.bin` (film decoding) in the same folder, for the Radeon HD 5770, also unchanged from linux-firmware. Copyright 2009-2017 Advanced Micro Devices, Inc. They have a licence of their own: they may be passed on in this form with its text, and may not be taken apart. The text is in [LICENSE.radeon](LICENSE.radeon).

## Not included
- **The video BIOS of any card maker.** The one for the Radeon X1900 is our own work: written from the Linux driver, the MIT licensed radeonhd driver and AMD's public register guide, never from a real BIOS.
- Names and logos of Apple, Mozilla and Debian as marks of this system.

## Pictures by others
Kanagawa (Hokusai, 1831) and Nøkken, Skogtroll and Soria Moria (Theodor Kittelsen, died 1914) are in the public domain.

## The figures of the G5 family
The thirteen figures and the wallpapers with them (package `anodizedos-team`) were drawn by an AI image model, Krea 2, from descriptions of our own. Its licence, the [Krea 2 Community License](https://krea.ai/krea-2-licensing), leaves the pictures to the one who makes them. We give the figures, the wallpapers with them and the poster away under CC0-1.0, like our logo: use them for anything. This does not cover the names of other companies on the poster. The model itself is not in AnodizedOS. The logo on the helmets, the cut-outs and the poster were made with programs of our own.

GeForce and Quadro are names of NVIDIA, Radeon is a name of AMD; they only say which card is meant. Neither company, nor Apple, has anything to do with these figures.
