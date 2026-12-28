# Tailscale for AnodizedOS (Power Mac G5)

The optional package `anodizedos-tailscale`: in the package source, not in the image. Made and measured on 2026-12-28.

**Result:** Tailscale 1.106.7 runs on the kernel of AnodizedOS 26 in an emulated PowerPC 970: login, ping, transfers both ways with equal checksums, Taildrop, firewall rules (nftables), clean stop. 47 MB of memory, about 0% processor time at rest. The speed on the real G5 stands below.

## What was in the way
1. **Go** needs a POWER8 on ppc64. `patches/maak.py` adds `GOPPC64=power4` to Go 1.27.5 (PowerPC 970: no VSX, isel, popcnt, lbarx, ldbrx, fri*). Result as a diff: `patches/go1.27.5-power4.patch`. Other processors keep the same code.
2. **Two faults in Tailscale and wireguard-go on every 64-bit big-endian Linux** (`patches/tailscale.py`), not ours:
   - TUNGETVNETHDRSZ gives a C int, `IoctlGetInt` reads it into 8 bytes: tailscaled does not start with a tun device.
   - The kernel gives the UDP_GRO size as a C int, the code reads 2 bytes: always 0, large transfers hang.
   Not reported to Tailscale yet; that is public, so it needs the owner's yes.
Crypto runs in plain Go (`-tags purego`), since the assembly needs a POWER8.

## Use
    ./haal.sh             sources (checked), our fixes
    ./bouw-go.sh          the patched Go, about 1 minute
    ./bouw-tailscale.sh   uit/g5/tailscaled, one static program of 27 MB (tailscale is a link to it), 20 s
    python3 g5check.py uit/g5/tailscaled      must say "0 not for the 970"
    ./vmtest.sh           emulated G5 with the real kernel against the PC, in a closed network, 30 s
    ./nettest.sh g5 970fx                     the same without a tun device, under qemu-user
    ./gotest.sh NAME SECONDS PACKAGES         Go's own tests on the emulated 970
    ./tstest.sh NAME SECONDS PACKAGES         Tailscale's own tests
    proef/getal                               conversions, bit counting, memmove and memclr against slow versions

Known failures that are not faults: util/linuxfw (the tests compare with little-endian bytes), derpserver TestRecordSavedSyn (qemu-user), nettest.sh on 'p8' (plain Go without the fixes).
`vmtest.sh` uses the container image, kernel and libraries of ~/Work/poweros read-only.

## The package and the item in the bar (2026-12-28)
    balk/bouw.sh          the item in the bar for the G5 (tailnet.c, one C file on top of src/widgets/widget.h of AnodizedOS)
    python3 pakket/licenties.py uit/licenties.txt     (with omgeving.sh) the licences of all parts
    ./pakket.sh           uit/pakket/anodizedos-tailscale_VERSION_ppc64.deb; HERZIENING=n when only our part changed
    balk/proef.sh [Light|Dark] [nl|en]                the item on this PC, private network of invented computers; STAP=stappen2 (files, exit node) or stappen3 (off, log out)
    vm/vol.sh             the whole AnodizedOS in the emulator (a copy of a test disk in uit/vol/schijf.qcow2), container ats-gui; vm/hand.sh (mouse and keys), vm/foto.sh NAME

Lessons: GTK colours a symbolic icon through its fill, lines vanish. The file window belongs in a program of its own: in the bar it holds everything up. Without a name server that answers, a name of our own takes 20 seconds (closed test network), so run vm/naamserver.py. An exit node never passes on private addresses, by design.

## On the real G5 (2026-12-28, dual 970, gigabit)
Plain network 939 to / 932 Mbit/s from the G5; through Tailscale 334 / 367, both cores 80-90% busy. No measurable load at rest, 31 to 50 MB. Measured with g5/lijn.py; g5/stand.sh shows what the package changed.

Every Tailscale release needs a new build; `uitgave/nieuw.py` tells when there is one.
