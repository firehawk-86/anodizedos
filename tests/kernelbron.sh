#!/bin/bash
# kernelbron.sh [OUR-FOLDER]: does src/kernel-bron.sh give the source that our kernel was really built from? Run it after every change of a kernel patch; it takes a minute. OUR-FOLDER: default build/linux-vlot-7.3.11
P=$(cd "$(dirname "$0")/.." && pwd); O=${1:-$P/build/linux-vlot-7.3.11}; D=$(mktemp -d -p "${TMPDIR:-/tmp}"); trap 'rm -rf "$D"' EXIT; A=$(ls "$O"/../broncode/eigen/linux-7.3.11.tar.xz 2>/dev/null)
bash "$P/src/kernel-bron.sh" "$D/k" $A || exit 1
v=$(cd "$D/k" && find . -type f ! -name .config | while read -r f; do cmp -s "$f" "$O/$f" || echo "$f"; done); s=$(diff "$D/k/.config" "$O/.config" | grep '^[<>]')
[ -z "$v$s" ] && echo "ok   the kernel source is complete: every file and every setting the same" || { echo "FAIL differs: $(head -5 <<< "$v") $(head -5 <<< "$s")"; exit 1; }
