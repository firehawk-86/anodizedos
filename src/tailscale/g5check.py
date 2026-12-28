#!/usr/bin/env python3
"""g5check.py BINARY: does it hold instructions the PowerPC 970 does not know? llvm-objdump with that processor prints <unknown> for them."""
import subprocess,sys,collections,re
def run(cpu): return subprocess.Popen(['llvm-objdump','-d','--no-show-raw-insn','--no-print-imm-hex',f'--mcpu={cpu}',sys.argv[1]],stdout=subprocess.PIPE,text=True).stdout
f='?'; bad=collections.Counter(); where={}; n=0
for a,b in zip(run('970'),run('pwr10')):
    m=re.match(r'[0-9a-f]+ <(.*)>:',a)
    if m: f=m[1]; continue
    p=b.split(None,1)
    if len(p)<2 or not p[0].endswith(':'): continue
    n+=1; ins=p[1].split()[0]; old=a.split(None,1)[1].split()[0]
    # isel and friends that llvm lets through for every processor
    if (old=='<unknown>' and ins!='<unknown>') or re.match(r'(isel|iselgt|isellt|iseleq|popcnt|ldbrx|stdbrx|lbarx|lharx|stbcx|sthcx|cmpb|fcpsgn|fri[mpzn]|fcfid[su]|fctiduz|fctiwuz|lx[vs]|stx[vs]|xx|xs|xv|m[tf]vsr|divde|divwe|cnttz|mod[us]|madd[lh]d|setb|br[dhw]$|vcipher|vpmsum|vshasigma|vaddudm|vsubudm|lfiwax|lfiwzx|addex|darn)',ins): bad[ins]+=1; where.setdefault(ins,collections.Counter())[f]+=1
print(f'{n} instructions, {sum(bad.values())} not for the 970')
for i,c in bad.most_common(40): print(f'  {i:10} {c:6}  '+', '.join(f'{k} {v}' for k,v in where[i].most_common(4)))
