#!/bin/bash
# kaart-vast.sh aan PACKAGE|uit : (on the G5, as root) the system itself recognises the Radeon HD: puts every file of the trial package (hd5770-gpu/uit/proef-hd5770-gpu.tar.zst) in its place and keeps what was there;
# "uit" puts everything back exactly as it was, also the rule that no start loads radeon by itself. Neither restarts anything. R=/folder: another root, for a test on the PC
set -e; R=${R:-}; K=${K:-/home/${SUDO_USER:-$USER}/proef/kaart}; B=$K/voor-vast.tar; N=$K/vast-nieuw.txt; REGEL=etc/modprobe.d/zz-kaartproef.conf
klaar() { [ -n "$R" ] || depmod -a; sync; }
case $1 in
aan) P=$(realpath "$2"); [ -e $B ] && { echo "already in place (kept: $B), first: uit"; exit 1; }; cd $R/; zstd -dc "$P" | tar tf - | sed 's#^\./##' | grep -v '/$' > $K/vast.txt; [ -s $K/vast.txt ]
  : > $N; o=; while read -r f; do if [ -e "$f" ] || [ -L "$f" ]; then o="$o $f"; else echo "$f" >> $N; fi; done < $K/vast.txt; [ -e $REGEL ] && o="$o $REGEL"
  tar cpf $B.deel $o; tar df $B.deel; mv $B.deel $B; sync
  zstd -dc "$P" | tar xpf - --no-overwrite-dir --no-same-owner; rm -f $REGEL; klaar; echo "in place: $(wc -l < $K/vast.txt) files, of which new: $(wc -l < $N); kept: $(tar tf $B | wc -l)";;
uit) [ -e $B ] || { echo "nothing to put back"; exit 1; }; cd $R/; while read -r f; do rm -f "$f"; done < $N; rmdir usr/lib/anodizedos/gl/r600 2>/dev/null || :; tar xpf $B; tar df $B; rm -f $B $N $K/vast.txt; klaar; echo "everything as it was";;
*) sed -n 2,3p "$0"; exit 1;; esac
