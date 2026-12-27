#!/bin/bash
# ff153-bewaar.sh [FILE...]: write src/ff153-eigen.patch again from the files that are already in it (plus FILE...); compares build/ff153/basis (source + patches of runlevel5) with build/ff153/src
cd "$(dirname "$0")/../build/ff153"; P=../../src/ff153-eigen.patch; L=$( (grep '^+++ b/' $P 2>/dev/null | cut -c7-; printf '%s\n' "$@") | sort -u | grep .)
for f in $L; do diff -u -L a/$f -L b/$f $([ -e basis/$f ] && echo basis/$f || echo /dev/null) src/$f; done > $P.n; mv $P.n $P; grep -c '^+++' $P
