#!/usr/bin/python3 -I
"""rest-cache.py (runs in the system, as root): which files, and how much of each, has the start really read? Asks the kernel with mincore what is in the page cache. Prints: pages-in-cache pages-total path"""
import ctypes, mmap, os, stat, sys
libc = ctypes.CDLL("libc.so.6", use_errno=True); P = 4096
libc.mmap.restype = ctypes.c_void_p; libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]; libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
for top in sys.argv[1:] or ["/usr", "/etc", "/var"]:
    for d, ds, fs in os.walk(top):
        for f in fs:
            p = os.path.join(d, f)
            try: s = os.lstat(p)
            except OSError: continue
            if not stat.S_ISREG(s.st_mode) or not s.st_size: continue
            try: h = os.open(p, os.O_RDONLY | os.O_NOATIME)
            except OSError: continue
            a = libc.mmap(None, s.st_size, 1, 1, h, 0); os.close(h)
            if a in (None, ctypes.c_void_p(-1).value): continue
            n = (s.st_size + P - 1) // P; v = (ctypes.c_ubyte * n)()
            if libc.mincore(a, s.st_size, v) == 0:
                k = sum(x & 1 for x in bytes(v))
                if k: print(k, n, p)
            libc.munmap(a, s.st_size)
