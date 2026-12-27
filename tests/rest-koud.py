#!/usr/bin/python3 -I
"""rest-koud.py LIST (runs on the G5 as root): how fast do the files of the start come from the stick when nothing is in memory yet?
Uses a second, read-only mount of the same squashfs, so running programs keep what they have. Puts the read-ahead back and the stick's content back in memory afterwards."""
import os, subprocess, sys, threading, time
S = "/run/live/medium/live/filesystem.squashfs"; M = "/tmp/rest/mnt"; RA = "/sys/block/sda/queue/read_ahead_kb"; L = [l.split(None, 2) for l in open(sys.argv[1]).read().splitlines()]
def sectors(): return int(open("/sys/block/sda/stat").read().split()[2])
def cold():
    subprocess.run(["umount", M], stderr=subprocess.DEVNULL); os.makedirs(M, exist_ok=True)
    for i in range(3): h = os.open(S, os.O_RDONLY); os.posix_fadvise(h, 0, 0, os.POSIX_FADV_DONTNEED); os.close(h); time.sleep(.3)
    # its own loop device: "mount -o loop" takes the one of the running system again, and then everything comes from memory
    global LO
    if LO: subprocess.run(["losetup", "-d", LO])
    LO = subprocess.run(["losetup", "-r", "-f", "--show", S], check=True, capture_output=True, text=True).stdout.strip(); subprocess.run(["mount", "-o", "ro", LO, M], check=True)
N = [0, 0]; LO = None
def read(files):
    n = 0
    for k, t, p in files:
        try:
            with open(M + "/" + p.lstrip("/"), "rb", buffering=0) as h:
                k, t = int(k), int(t)
                if k >= t * .9:
                    while b := h.read(1 << 20): n += len(b)
                else:   # only part of it was used: read that share in pieces spread over the file, as page faults do
                    for i in range(0, k, 32): os.pread(h.fileno(), 32 * 4096, (i * t // k) * 4096); n += 32 * 4096
        except OSError: N[1] += 1
    N[0] += n; return n
old = open(RA).read(); 
try:
    for name, ra, threads in (("now (1024 KB)", 1024, 1), ("256 KB", 256, 1), ("1024 KB, 2 readers", 1024, 2)):
        if len(sys.argv) > 2 and sys.argv[2] not in name: continue
        open(RA, "w").write(str(ra)); cold(); s = time.time(); a = sectors(); T = [threading.Thread(target=read, args=(L[i::threads],)) for i in range(threads)]; [t.start() for t in T]; [t.join() for t in T]; print('  %d MB unpacked, %d files not found' % (N[0] >> 20, N[1]))
        print(f"{name}: {time.time() - s:.1f} s, {(sectors() - a) / 2048:.0f} MB from the stick", flush=True)
    if len(sys.argv) > 3 and sys.argv[2] == 'terug': raise SystemExit
    # what it would cost if everything stood together at the front of the file (mksquashfs -sort): that many MB in one go
    if len(sys.argv) > 3:
        cold(); subprocess.run(["umount", M]); s = time.time(); a = sectors(); n = 0
        with open(S, "rb", buffering=0) as h:
            os.posix_fadvise(h.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
            while n < int(sys.argv[3]) << 20 and (b := h.read(4 << 20)): n += len(b)
        print(f"in one piece: {time.time() - s:.1f} s, {(sectors() - a) / 2048:.0f} MB from the stick", flush=True)
finally:
    open(RA, "w").write(old); subprocess.run(["umount", M], stderr=subprocess.DEVNULL); LO and subprocess.run(["losetup", "-d", LO])
    if "snel" in sys.argv: raise SystemExit   # reading everything back: "rest-koud.py LIST terug"
    s = time.time(); b = bytearray(4 << 20); n = 0
    with open(S, "rb", buffering=0) as h:
        while k := h.readinto(b): n += k
    print(f"whole file back in memory: {n / 1e6 / (time.time() - s):.0f} MB/s, {time.time() - s:.0f} s")
