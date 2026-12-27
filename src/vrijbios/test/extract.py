#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Copy whole functions, unchanged, out of kernel source files.
usage: extract.py file.c:func,func ... > out.c"""
import re
import sys

for arg in sys.argv[1:]:
    path, names = arg.split(':')
    text = open(path, encoding='latin-1').read()
    print('\n/* ---- from %s ---- */' % path.split('/')[-1])
    for name in names.split(','):
        # definition: starts in column 0, "{" on its own line, ends with "}" in column 0
        m = re.search(r'^(?:[a-z][^\n;(){}=]*\n)?(?:[a-z][^\n;(){}=]*[ *])?%s\([^;{]*\)\n\{\n.*?^\}\n' % name,
                      text, re.M | re.S)
        if not m:
            sys.exit('%s not found in %s' % (name, path))
        print('#line %d "%s"' % (text[:m.start()].count('\n') + 1, path))
        print(m.group(0))
