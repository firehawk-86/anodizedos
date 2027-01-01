#!/usr/bin/python3
"""opstart-inzet.py BOOTX BLOCK OUT: the start file BOOTX with BLOCK (src/opstartblok) as the first lines of its script. What is there already, the lines that load GRUB in whatever way, stays as it is behind it"""
import sys
s, b = (open(x, encoding="latin-1").read() for x in sys.argv[1:3]); k = "<BOOT-SCRIPT>\n"
assert b.endswith("\n") and "<" not in b and "&" not in b, "not a block of ours"
assert s.count(k) == 1 and "null-console" not in s, "this start file has another script than ours, or the block is in it already"
open(sys.argv[3], "w", encoding="latin-1").write(s.replace(k, k + b))
