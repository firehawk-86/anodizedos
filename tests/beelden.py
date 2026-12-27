#!/usr/bin/python3
"""beelden.py PID [SECONDS]: how many new pictures a second mpv really puts out through the video part of the card (vo=xv), counted in its shared picture memory. On the Mac itself, as root; it only reads.
For a program without a control socket (Cathode), or an mpv that somebody else started. 24 pictures a second and no long gaps = nothing lost."""
import ctypes, sys, time
pid = sys.argv[1]; D = float((sys.argv[2:] or [14])[0]); c = ctypes.CDLL(None); c.shmat.restype = ctypes.c_void_p; c.shmat.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_int]; B = []
for l in open("/proc/sysvipc/shm").read().splitlines()[1:]:
    f = l.split()
    if f[4] == pid and int(f[3]) > 300000: n = int(f[3]); B.append(memoryview((ctypes.c_ubyte * n).from_address(c.shmat(int(f[1]), None, 0o10000))))
if not B: sys.exit("no shared pictures: not vo=xv, or not this program")
print("bytes a picture:", [len(b) for b in B], "(1920x1080 = 3110400, 1280x720 = 1382400)")
y = len(B[0]) * 2 // 3; S = [b[y // 10:y * 9 // 10:y // 311] for b in B]; old = [s.tobytes() for s in S]; last = [0] * len(B); T = []; t0 = time.monotonic()
while (t := time.monotonic()) - t0 < D:
    for i, s in enumerate(S):
        if (k := s.tobytes()) != old[i]:
            old[i] = k
            if t - last[i] > .012: T.append(t)   # the same picture seen while it was being written
            last[i] = t
    time.sleep(.003)
d = sorted((b - a) * 1000 for a, b in zip(T, T[1:])); m = d[len(d) // 2]
print("%d new pictures in %.0f s = %.1f a second; usual gap %.0f ms; gaps over 1.6 x that: %d, longest %.0f ms" % (len(T), D, len(T) / D, m, sum(x > 1.6 * m for x in d), d[-1]))
