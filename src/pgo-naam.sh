#!/bin/bash
# pgo-naam.sh FROM TO DIR NEWDIR: copy recorded profiles (.gcda) for a build in another folder (gcc puts the build folder in the file name)
set -e; mkdir -p "$4"; cd "$3"; find . -name '*.gcda' -printf '%f\n' | while read -r f; do cp "$(find . -name "$f" | head -1)" "$4/${f/"$1"/"$2"}"; done; ls "$4" | wc -l
