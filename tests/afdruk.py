"""afdruk.py ROOT > LIST: path, type, mode and SHA-256 of every file that belongs to the system (not to this one computer or its users)"""
import hashlib, os, stat, sys
R = sys.argv[1].rstrip("/"); TAKE = ("usr", "etc", "boot", "opt", "lib", "bin", "sbin", "var/lib/dpkg/info", "var/lib/dpkg/status")
for t in TAKE:
    top = os.path.join(R or "/", t)
    if os.path.islink(top): continue
    walk = [(os.path.dirname(top), [], [os.path.basename(top)])] if os.path.isfile(top) else os.walk(top)
    for d, ds, fs in walk:
        for n in fs + [x for x in ds if os.path.islink(os.path.join(d, x))]:
            p = os.path.join(d, n); s = os.lstat(p); q = os.path.relpath(p, R or "/")
            if stat.S_ISLNK(s.st_mode): h = "-> " + os.readlink(p)
            elif stat.S_ISREG(s.st_mode):
                H = hashlib.sha256()
                try:
                    with open(p, "rb") as f:
                        while b := f.read(1 << 20): H.update(b)
                except PermissionError: H.update(b"?")
                h = "%04o %s" % (s.st_mode & 0o7777, H.hexdigest())
            else: continue
            print(q + "\t" + h)
