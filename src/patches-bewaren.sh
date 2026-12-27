#!/bin/bash
# patches-bewaren.sh: write all our changes in the two big source folders (which the PC backup skips) to src/kernel-g5.patch and src/firefox-g5.patch
cd "$(dirname "$0")/.."; T=$(mktemp -d); trap 'rm -rf $T' EXIT; R=$PWD
one() { # archive folder prefix list out
  sed "s#^#$3#" $4 > $T/t; tar -C $T -xf $1 -T $T/t 2>/dev/null; (cd $T/$3 && while read -r f; do [ -f $f ] && diff -u --label a/$f --label b/$f $f $R/$2/$f; done < $4) > $5; echo "$5: $(grep -c '^+++' $5) files"; }
(cd build/linux-schermuit; find . -newermt '2026-12-23 00:00' -name '*.[chS]' -printf '%P\n' | grep -vE '\.mod\.c$|^include/(generated|config)|generated|debian/|^usr/|^scripts/|_reg_safe\.h|^\.') > $T/k; one build/linux-7.3.10.tar.xz build/linux-schermuit linux-7.3.10/ $T/k $R/src/kernel-g5.patch; cp build/linux-anodizedos/.config src/kernel-g5.config
(cd build/ffsrc/src; find . -newermt '2026-12-23 12:00' -type f \( -name '*.cpp' -o -name '*.h' -o -name '*.c' -o -name '*.rs' -o -name '*.mjs' -o -name '*.css' -o -name '*.js' -o -name '*build' -o -name '*.yaml' -o -name '*.glsl' -o -name '*.toml' -o -name '*.py' -o -name '*.configure' \) -printf '%P\n' | grep -v '^debian/\|^obj') > $T/f; one $(ls build/ffsrc/firefox_*.orig.tar.xz) build/ffsrc/src firefox-146.0.1/ $T/f $R/src/firefox-g5.patch
