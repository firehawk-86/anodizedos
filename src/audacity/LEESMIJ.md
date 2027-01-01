# Audacity 3.7.8 for the G5

Debian's own package for ppc64 stops at 2.4.2 (2020) and cannot be installed any more. Everything from 3.0 on stops the build on a big endian processor. Started on 1 January 2027, when the first iMac G5 owner asked for it on MacRumors.

- `kamer.sh`: the build room (container pwr-audacity, 2 minutes). `bouw.sh`: the package, 6 to 7 minutes, in `build/audacity/debs/`. Source: snapshot.debian.org, audacity 3.7.8+dfsg-1 (in `build/audacity/bron/`, sha1 checked).
- `big-endian-projects.patch`: the sound blocks, the texts and the numbers in a project file are little endian, as on a PC.
- `big-endian-start.patch`: without it no window ever comes (semctl gets an int instead of a union, the lock is shut from the start).
- `big-endian-export.patch`: export through another program did not compile, and would have made the sound useless.
- Version 4 (Qt 6, another interface) has the same block in the same place. Not tried; heavier for a G5.

Tried in the emulator (1.1.32, 1 January 2027): open WAV, FLAC and MP3; cut, fade, a Nyquist effect (exactly half); export WAV, FLAC, OGG and MP3; play into a simulated output; spectrum; a second start hands its file to the first, and it starts again after quitting; a project from the emulator in the PC version 3.7.3 and one from the PC in the emulator. WAV and FLAC made from the PC project are the same as the source, every sample.

Not tried: recording from a microphone, LV2, LADSPA and VAMP plug-ins, export through another program, projects of Audacity 2 (.aup).

Still to think about: the welcome window advertises the test version of Audacity 4, which does not exist for the G5. The look is light by default, also in our dark appearance (Audacity has a dark one of its own).

## On the owner's Mac (dual-core 2.0, 1 January 2027, with their yes)

Installed next to 1.1.32: 10 new packages, nothing upgraded. Window after 3.1 s the first time, then 2.1 to 2.2 s. Cut, fade, WAV and MP3 as in the emulator. A song of 4 minutes: open 2.8 s, fade 2.6 s, normalize 3.4 s, MP3 13.5 s.

Playing into a simulated output (`proef/meet4.sh` with `proef/omgeving.sh`, compared with `proef/stukken.py`): no gaps or jumps, three times. Open points:
- The first time the first 0.5 s was missing: see below.
- 84% of one processor while playing: see below.
- About 0.03 s is missing at the end each time (aplay plays it all): not looked into.
- Nobody has listened to it yet.

The remote control knows `DefaultPlayStop:`, not `PlayStop:`. The welcome window comes back until it is ticked off.

## Where the processor time goes (perf, 1 January 2027, on the Dual with the HD 5770)

Playing, window in sight: 85 to 122% of one processor for Audacity and 21 to 31% for the X server; the sound itself is less than 3% of it. More than half is TrackPanel drawing every track again, a quarter the level meters (MeterPanel::OnMeterUpdate, 30 a second). Cause of the first: the play line updates the scroll bars 20 times a second, and Viewport::UpdateScrollbarsForTracks() always asks for a full redraw when the project is longer than the screen. `play-line-redraw.patch` leaves that out when nothing moved.

Measured with the window in sight, before and after: Audacity 85 to 38% of one processor, X server 21 to 10%; with nothing playing 19 to 9%. The play line leaves nothing behind (three pictures).

The missing start: only the FIRST play after opening Audacity lost 0.42 to 0.5 s, always a whole number of blocks of 1102 samples. Audacity delivered those blocks silent itself (`proef/blokjes.c`, a listener between Audacity and ALSA). Cause: `mbHasSoloSequences` has no value until the sound runs, but the buffers are filled before that; with rubbish in that memory every track without solo is made silent. `first-play-silent.patch` counts before the filling. `MALLOC_PERTURB_=165` fills new memory with rubbish on purpose and calls the fault up (`proef/solo.sh`). Emulator, 1 January 14:36: without the patch the first play is silent for more than 14 blocks, the second is not; with it the first and second play are the same, block by block.

The packages in build/audacity/debs/ (14:25) have all five patches, and since 1 January 18:59 they are on the owner's Mac too (`dpkg -i`, no restart).

Measured there, 19:01 to 19:03, into and out of a simulated output, with MALLOC_PERTURB_=165 so that the fault would show:
- Playing 10 s twice: the FIRST play starts at 10.001 s in the song, as the second does; no gaps, no jumps. 38% of one processor, X server 10%; nothing playing 9 and 1%.
- Recording 14 s that pw-play plays: 11.86 s recorded until the stop, no gaps, no jumps, right level, and the track on the screen is right. 46% of one processor, X server 17%. Export to WAV good.
- Against the original sample by sample: -80 dB below 2 kHz, -61 to 8 kHz, -54 to 15 kHz; only above 17 kHz more, from PipeWire's conversion 44100 -> 48000 -> 44100, not from Audacity.
- The welcome window does not always come: a script must not wait for it.

The owner opened a song of their own on 1 January, after 19:04: it plays and there is sound.
