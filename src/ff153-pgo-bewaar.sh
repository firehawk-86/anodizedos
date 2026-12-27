#!/bin/bash
# ff153-pgo-bewaar.sh FILE...: write src/ff153-pgo.patch again: what build/ff153pgo/src has more than basis + ff153-eigen.patch, for the files already in it plus FILE...
set -e; cd "$(dirname "$0")/../build"; P=../src/ff153-pgo.patch; T=$(mktemp -d); L=$( (grep '^+++ b/' $P 2>/dev/null | cut -c7-; printf '%s\n' "$@") | sort -u | grep .)
for f in $L $(grep '^+++ b/' ../src/ff153-eigen.patch | cut -c7-); do mkdir -p $T/$(dirname $f); [ -e ff153/basis/$f ] && cp ff153/basis/$f $T/$f; done; patch -d $T -p1 -s --no-backup-if-mismatch < ../src/ff153-eigen.patch
for f in $L; do diff -u -L a/$f -L b/$f $([ -e $T/$f ] && echo $T/$f || echo /dev/null) ff153pgo/src/$f; done > $P.n || true; mv $P.n $P; grep -c '^+++' $P; find $T -type f -delete; find $T -type d -empty -delete
