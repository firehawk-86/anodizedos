#!/bin/bash
# typ.sh CONTAINER password|"text" [ret]: type in the emulator through its keyboard; "password" = the one of tests/testaccount (never shown)
cd "$(dirname "$0")/.."; t=$2; [ "$t" = password ] && t=$(cut -d: -f2 tests/testaccount | tr -d '\n')
M=$(podman exec $1 printenv MON 2>/dev/null); M=/work/tests/run/${M:-mon}
{ for ((i=0;i<${#t};i++)); do c=${t:i:1}; case "$c" in [a-z0-9]) k=$c;; [A-Z]) k=shift-${c,,};; ' ') k=spc;; -) k=minus;; .) k=dot;; ,) k=comma;; /) k=slash;; _) k=shift-minus;; '!') k=shift-1;; '@') k=shift-2;; '#') k=shift-3;; '$') k=shift-4;; *) echo "no key for one character" >&2; exit 1;; esac; echo "sendkey $k"; sleep .15; done; [ "$3" = ret ] && echo "sendkey ret"; sleep .3; } | podman exec -i $1 socat -t1 - unix-connect:$M >/dev/null
