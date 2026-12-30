# Cathode
Searching and watching YouTube without its website, made for the Power Mac G5. The website keeps both processors busy before a film starts; Cathode asks YouTube's data service directly and lets mpv play the film inside its window.

| File | What it does |
|---|---|
| `cathode.c` | the window, the way from page to page, what is remembered |
| `ontleed.c` | turns YouTube's answers into a list; no window, no network, so it can be tested by itself (`proef.c`) |
| `raster.c` | draws the films; each one once into a picture on the graphics card |
| `speler.c` | starts mpv (`--wid`, a private line instead of a socket on disk) and the helper |
| `cathode-zoek` | Python, keeps yt-dlp loaded: 1.3 to 2.3 s per film on a G5 instead of 5.7 |

- **Measured on the real G5 (dual 2.0, X1900, version 19, 2026-12-26, unlocked screen, local films, because YouTube asked for its bot check that afternoon):** window after 0.8 to 1.3 s, search results after 0.9 to 1.2 s. Load of both processors together: 720p at 25 pictures a second 20% (window) and 21% (full screen), no pictures lost; 720p at 60 a second 51% and 48%, 6 of 600 lost in the window, none full screen; 480p at 30 a second 13%; only sound with the list in sight 4%. So 720p stays the default. Sound arrives (330 Hz tone recorded) and goes on in the list; the screensaver is held off while a film is in sight and let go after closing. A film straight from YouTube (Spring, YouTube's 720p, 1280x536 at 24 a second, version 20): 16% in the window over 45 s, 15% full screen, nothing lost, no stops to load, picture 5.1 s after the click (`echt-g5.sh`). `meet-g5.sh` (with `lokaal`: films from ~/proef/cathode/film; with `achter`: behind a locked screen), `geluid-g5.sh`, `proef-zoek`.
- **Kept on this Mac only:** `~/.local/share/cathode/volgt.tsv` (channels) and `gekeken.tsv` (films, with the place where you stopped), `~/.config/cathode.ini` (size, volume, quality), pictures in `~/.cache/cathode` (two weeks, 40 MB at most; an own store, because SoupCache of libsoup gives nothing back on this big-endian Mac). No account, no cookies.
- **Comments:** beside the film, under "Comments". Asked for only when that side is in sight: twenty at a time by scrolling, after 200 with a button; replies per comment. No profile pictures, so nothing extra is fetched. A time such as 1:23 in a comment or description goes to that place in the film. Reading only: writing needs an account, and Cathode has none. On the G5 (2026-12-27, a film playing): twenty comments 0.4 s after the click (`reacties-g5.sh`). Load of both processors with a film of 1080p in the window: 60% without comments, 48% with them in sight (another part of the film), 76% for a few seconds while they open, 64% while scrolling loads more; no pictures lost (`reacties-meet-g5.sh`, an otherwise idle G5). There is no room for a second heavy job beside 1080p.
- **Picture quality:** 720p at first; H.264 only, the same rules as `/etc/mpv/mpv.conf`. 1080p only up to 30 pictures a second; a film that has it only at 50 or 60 is shown in 720p, and the menu says why. The dot in the menu stands at what is in sight; the size you chose is kept for the next film.
- **No tricks:** when YouTube asks for a check or a login, Cathode says so and offers to open the page in the browser.
- **When no film plays any more** YouTube has changed something: a newer yt-dlp is the repair. When searching fails: `ontleed.c`.
- **Keys:** space or K pause, arrows 5 seconds and volume, J and L 10 seconds, F full screen, M mute, Control+F search, Escape back.
- **Without asking YouTube:** `proef-dienst.py` answers from kept files (`CATHODE_DIENST`), `proef-zoek` gives local films (`CATHODE_HULP`).
- **Try it on a PC:** container `pwr-cathode`, `bouw-pc.sh`, then `proef.sh`. **For the G5:** `bouw.sh`, `pakket.sh`.
