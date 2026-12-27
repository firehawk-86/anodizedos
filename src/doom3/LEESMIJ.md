# Doom 3 on AnodizedOS

*Programs and Updates* > Games > Doom 3 installs the engine: dhewm3 1.5.5 (GPL-3, https://dhewm3.org) with the AltiVec code that id Software wrote for the Mac (`altivec.patch`) and a small measuring patch (`meten.patch`).

**The game is not part of it.** The first start offers two ways:

- **Free demo**: 485 MB, fetched from a university's copy of id Software's own server and checked. The demo has its own licence, shown before the first start.
- **The game you own**: point at your discs, Steam folder or another Mac. Needed: the original Doom 3 of 2004, with update 1.3.1 (`pak000.pk4` to `pak008.pk4`). The expansion Resurrection of Evil is copied too. The BFG Edition does not work.

Everything is in `~/Games/Doom 3`, saved games are in `~/.local/share/dhewm3`. Removing the program leaves both in place.

The first start is full screen at the size of the desktop; after that the choice in the game's menu counts (System, or F10 for everything).

A graphics card with 3D is needed. On a Power Mac G5 Dual Core 2.0 with a Radeon X1900 the start of the second demo level ran at 41 pictures a second at 1920x1200 (2026-12-26).
