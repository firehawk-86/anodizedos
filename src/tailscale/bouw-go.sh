#!/bin/bash
# bouw-go.sh: fresh copy of Go 1.27.5 (go-origineel) + patches/maak.py + new compiler rules -> go/
cd "$(dirname "$0")" && . ./omgeving.sh || exit 1; rm -rf ./go; cp -r --reflink=auto go-origineel go && python3 patches/maak.py $W/go || exit 1
(cd go/src/cmd/compile/internal/ssa/_gen && GOROOT=$W/go-origineel $W/go-origineel/bin/go run . >$W/uit/regels.log 2>&1) || { tail -20 uit/regels.log; exit 1; }
gofmt=$W/go-origineel/bin/gofmt; $gofmt -w go/src/cmd/compile/internal/ssa/config.go go/src/cmd/compile/internal/ppc64/ssa.go go/src/cmd/internal/obj/ppc64/obj9.go go/src/cmd/compile/internal/ssagen/intrinsics.go
(cd go/src && GOROOT_BOOTSTRAP=$W/go-origineel ./make.bash > $W/uit/make.log 2>&1) || { tail -15 uit/make.log; exit 1; }
git diff --no-index --src-prefix=a/ --dst-prefix=b/ go-origineel/src go/src | sed 's#a/go-origineel/#a/#g;s#b/go/#b/#g' > patches/go1.27.5-power4.patch; tail -3 uit/make.log; wc -l patches/go1.27.5-power4.patch
