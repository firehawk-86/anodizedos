#!/usr/bin/env python3
# themakijk.py CSS: what a GTK theme is made of: number of rules and selectors, and the names that take most room
import re,collections,sys
s=open(sys.argv[1]).read(); print(len(s),'bytes'); s=re.sub(r'/\*.*?\*/','',s,flags=re.S); R=re.findall(r'([^{}]+)\{([^{}]*)\}',s)
print('rules',len(R),'selectors',sum(len(a.split(',')) for a,b in R),'bytes selectors',sum(len(a) for a,b in R),'bytes bodies',sum(len(b) for a,b in R))
c=collections.Counter()
for a,b in R:
    for x in a.split(','):
        for k in set((m[0] or m[1]) for m in re.findall(r'([.#][A-Za-z][\w-]+)|(?<![\w.#-])([a-z][\w-]+)',x)): c[k]+=len(x)
print(' '.join('%s:%d'%k for k in c.most_common(int(sys.argv[2]) if len(sys.argv)>2 else 100)))
