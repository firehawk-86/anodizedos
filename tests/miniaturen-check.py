"""miniaturen-check.py ROOT: does every wallpaper of ours have its small picture, with the name and the date of the picture inside?"""
import hashlib, os, struct, sys
R, D, M = sys.argv[1], "/usr/share/backgrounds/anodizedos", "/usr/share/anodizedos/miniaturen"; fout = []; N = [n for n in os.listdir(R + D) if n.endswith(".jpg")]
for n in N:
    u = "file://" + D + "/" + n; p = R + M + "/" + hashlib.md5(u.encode()).hexdigest() + ".png"
    try: b = open(p, "rb").read()
    except OSError: fout.append(n + " has none"); continue
    t = {}; i = 8
    while i < len(b):
        l = struct.unpack(">I", b[i:i + 4])[0]
        if b[i + 4:i + 8] == b"tEXt": k, w = b[i + 8:i + 8 + l].split(b"\0", 1); t[k.decode()] = w.decode()
        i += 12 + l
    if t.get("Thumb::URI") != u or float(t.get("Thumb::MTime", 0)) != int(os.stat(R + D + "/" + n).st_mtime): fout.append(n + " does not fit")
print("; ".join(fout[:4]) if fout else "%d small pictures fit their wallpapers" % len(N)); sys.exit(1 if fout or not N else 0)
