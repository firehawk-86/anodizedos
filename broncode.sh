#!/bin/bash
# broncode.sh FOLDER: put the complete source of a release next to its images: FOLDER/source-1.tar, source-2.tar ... (each under 2 GB, the limit of GitHub), and write in FOLDER/SOURCES.txt which file holds what. Called by uitgave.sh.
# build/broncode/debian is filled and checked by broncode.py and kept for the next release; build/broncode/eigen holds what does not come from Debian. Our own changes are in the repository itself.
set -e; cd "$(dirname "$0")/.."; T=$1; B=build/broncode; E=$B/eigen; mkdir -p $B/debian $E; python3 -I publiek/broncode.py "$T/SOURCES.txt" $B/debian
K=$(sed -n 's/^linux-upstream \([0-9.]*\)-.*/\1/p' "$T/SOURCES.txt"); F=$(sed -n 's/^firefox \([0-9a-z.]*\)-.*/\1/p' "$T/SOURCES.txt"); rm -rf $E/.nu; mkdir $E/.nu
[ -s $E/linux-$K.tar.xz ] || { mkdir -p $E/.deel; curl -sSf -o $E/.deel/linux-$K.tar.xz https://cdn.kernel.org/pub/linux/kernel/v${K%%.*}.x/linux-$K.tar.xz; curl -sSf -o $E/.deel/sums.asc https://cdn.kernel.org/pub/linux/kernel/v${K%%.*}.x/sha256sums.asc
 (cd $E/.deel; grep " linux-$K.tar.xz$" sums.asc | sha256sum -c -) || { echo "the source of the kernel does not have the right checksum"; exit 1; }; mv $E/.deel/linux-$K.tar.xz $E/; }   # its own name only after the check: what broke off halfway is not taken for good the next time
ln $E/linux-$K.tar.xz $E/.nu/; cp build/linux-vlot-$K/.config $E/.nu/linux-$K-anodizedos.config; cp --reflink=auto build/ff153/dl/firefox-$F.source.tar.xz build/ffmpeg/ffmpeg-*.tar.xz $E/.nu/
git -C build/doom3/dhewm3 archive --prefix=dhewm3/ HEAD | xz -T0 > $E/.nu/dhewm3-$(git -C build/doom3/dhewm3 log -1 --format=%h).tar.xz
tar -cJf $E/.nu/whitesur.tar.xz --exclude=.git --sort=name --owner=0 --group=0 theme
python3 -I - "$T" $B/debian $E/.nu <<'P'
import os, re, sys, tarfile
T, D, E = sys.argv[1:]; GROOT = 1_950_000_000; kop, rij = open(T + "/SOURCES.txt").read().split("\n\n", 1); deel = {}; dozen = [[0, []]]
def meet(p): return sum(os.path.getsize(os.path.join(w, f)) // 512 * 512 + 2048 for w, _, fs in os.walk(p) for f in fs) if os.path.isdir(p) else os.path.getsize(p) + 2048
EIGEN = {"firefox": "firefox-", "linux-upstream": "linux-"}; uit = []; stukken = [(E + "/" + f, "not-debian/" + f) for f in sorted(os.listdir(E))]
for l in rij.splitlines():
    n, v = l.split()[:2]; v = re.sub(r"\+(poweros|anodizedos)\d+$", "", v).replace(":", "%3a")
    if n not in EIGEN and not n.startswith("anodizedos-"): stukken.append((f"{D}/{n}_{v}", f"debian/{n}_{v}"))
for p, naam in dict.fromkeys(stukken):   # some sources are named twice: Debian's parts of it and ours
    g = meet(p); d = next((d for d in dozen if d[0] + g < GROOT), None) or dozen.append([0, []]) or dozen[-1]; d[0] += g; d[1].append((p, naam)); deel[naam] = dozen.index(d) + 1
for i, (g, inh) in enumerate(dozen, 1):
    def netjes(m): m.uid = m.gid = 0; m.uname = m.gname = ""; return m
    with tarfile.open(f"{T}/source-{i}.tar", "w", format=tarfile.GNU_FORMAT) as t:
        for p, naam in sorted(inh, key=lambda x: x[1]): t.add(p, "source/" + naam, filter=netjes)
    print(f"source-{i}.tar {os.path.getsize(f'{T}/source-{i}.tar') / 1e9:.2f} GB, {len(inh)} parts")
for l in rij.splitlines():
    n, v = l.split()[:2]; v = re.sub(r"\+(poweros|anodizedos)\d+$", "", v).replace(":", "%3a")
    w = next((k for k in deel if n in EIGEN and k.startswith("not-debian/" + EIGEN[n]) and k.endswith(".tar.xz")), f"debian/{n}_{v}"); uit.append(l + ("  the repository itself" if n.startswith("anodizedos-") else f"  source-{deel[w]}.tar"))
uit += ["", "Not from Debian:"] + [f"{k[11:]}  source-{deel[k]}.tar" for k in sorted(deel) if k.startswith("not-debian/")]
open(T + "/SOURCES.txt", "w").write(kop + "\n\n" + "\n".join(uit) + "\n")
P
rm -rf $E/.nu
