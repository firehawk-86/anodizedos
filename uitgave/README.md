# How an installed AnodizedOS gets its updates

Nobody has to install again. *Programs and Updates* (or `apt update && apt upgrade`) brings a new kernel, a new Anode, a changed desktop and Debian's own updates in one go.

| Part | Where it comes from |
|---|---|
| **anodizedos-system** | our programs, settings, start-up, repaired 3D libraries; names the kernel and the programs every computer should have |
| **anodizedos-look** | icons, themes, wallpapers (60 MB); a new version only when something in it changed |
| **anodizedos-team** | the pictures of the G5 family (14 MB); a new version only when one of them changed |
| **firefox** (Anode), kernel, mpv, X server, GTK, GLib, window manager, dock, PDF reader | built by us, see BUILDING.md |
| everything else | Debian Ports, **frozen on the day this version was made and tested** (snapshot.debian.org) |

**Why frozen?** Debian offers this processor only as "sid", which changes every day. On 25 December 2026 a whole new version of the desktop arrived there overnight. With a fixed date everybody runs the set that was tested, and programs added later still fit. Every update of AnodizedOS moves the date. The price: a repair by Debian reaches people when we make the next version, not the same day.

**How the owner notices.** Once a day (`updates-kijk`) the Mac fetches the lists; nothing is installed by itself. While something is waiting a small arrow stands in the bar (`src/widgets/updates.c`), and there is one message at login. A click opens *Programs and Updates*. After every installation, also from a terminal, the list is counted again (`apt.conf.d/61anodizedos-updates`), so the arrow goes away when everything is done.

**What stays as it is**
- A setting in `/etc` is replaced only when it is still exactly as an earlier version left it (`bijwerk-etc.py`). What the owner changed or removed is left alone.
- A service the owner switched off stays off.
- The previous kernel stays on the disk and in the start menu: *Previous kernel, if the new one does not start*.
- Files of ours in the place of a Debian file are registered as diversions of `anodizedos-system`: an update of Debian's package lands beside them.

## How we notice
`uitgave/nieuw.py` compares our newest approved image (`build/goed-*/stand.tsv`, made by `uitgave/stand.sh FOLDER`) with kernel.org, Mozilla, ffmpeg.org, Debian Ports and Debian's security tracker. *Nu doen* (do now): the kernel, the browser, everything we built or copied ourselves, and holes in programs that read things from the internet. *Mag wachten* (can wait): the rest. On the owner's PC the watchdog runs it once a day and mails what is new.

A hole in the browser or in something that reads from the internet: a version soon. Everything else together, about once a month.

## Making a version
1. Move the date in `overlay/etc/apt/sources.list.d/anodizedos.sources` if Debian should move too, raise `uitgave/versie`.
2. `bash build-all.sh` builds the image; at its end `uitgave/pakket.py` makes the three packages and installs them in the image itself.
3. Add the settings of this version to the history: `bash uitgave/geschiedenis.sh build/AnodizedOS-1.1-g5.iso`.
4. When the image is approved: `bash uitgave/stand.sh build/goed-...`, so that the daily comparison starts from the new version.
5. `bash uitgave/bron.sh FOLDER KEY` collects everything and signs it. Test it: `tests/bijwerkproef.sh`. The same test with a restart and a verdict runs in a box on another machine (`tests/nas/zet.sh`), one round per older public version: every version that is out must be able to update to the new one.
6. Put the files of FOLDER online as the assets of one GitHub release with a fixed tag (`packages`), replacing the old ones; `Packages` and `InRelease` last.
