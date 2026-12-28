#!/usr/bin/python3
"""licenties.py OUT: the licences of everything that is inside the program (Go itself and every module), from the sources it was built from."""
import glob, os, subprocess, sys
W = os.environ["W"]; go = W + "/go/bin/go"; tags = subprocess.run(["sed", "-n", "s/.*--remove=\\([a-z0-9_,]*\\).*/\\1/p", W + "/bouw-tailscale.sh"], capture_output=True, text=True).stdout.strip()
tags = "purego,ts_include_cli," + ",".join("ts_omit_" + t for t in tags.split(","))
r = subprocess.run([go, "list", "-deps", "-tags", tags, "-f", "{{with .Module}}{{.Path}} {{.Version}}\t{{.Dir}}{{end}}", "./cmd/tailscaled"], cwd=W + "/tailscale", capture_output=True, text=True, env={**os.environ, "GOARCH": "ppc64", "CGO_ENABLED": "0", "GOPPC64": "power4"}, check=True).stdout
uit = open(sys.argv[1], "w"); n = 0; zonder = []
for naam, d in [("Go (compiler and standard library)", W + "/go-origineel")] + [tuple(x.split("\t")) for x in sorted(set(filter(None, r.split("\n"))))]:
    f = [x for x in sorted(glob.glob(d + "/*")) if os.path.basename(x).upper().split(".")[0].split("-")[0] in ("LICENSE", "LICENCE", "COPYING", "NOTICE", "PATENTS") and os.path.isfile(x)]
    if not f: zonder.append(naam)
    n += 1; uit.write("=" * 78 + f"\n{naam}\n" + "=" * 78 + "\n" + "\n".join(open(x, errors="replace").read() for x in f) + "\n")
print(n, "parts; without a licence file:", zonder or "none")
