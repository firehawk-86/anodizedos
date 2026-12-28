#!/bin/bash
# blad.sh OUT PREFIX NAME...: put parts of the pictures of proef.sh beside each other
cd "$(dirname "$0")/../uit/beeld"; o=$1 p=$2; shift 2; a=(); for n in "$@"; do a+=("(" "$p-$n.png" -crop "${KNIP:-345x450+555+0}" +repage -bordercolor "#d33" -border 1 ")"); done; magick "${a[@]}" +append -scale "${S:-130%}" "$o.png"
