# vergelijk.py A B: counts how much two files with pixels differ
import sys, numpy as np
a=np.memmap(sys.argv[1],np.uint8,'r').astype(np.int16); b=np.memmap(sys.argv[2],np.uint8,'r').astype(np.int16); d=np.abs(a-b)
print('bytes',a.size,'different',int((d>0).sum()),'by more than 1:',int((d>1).sum()),'by more than 8:',int((d>8).sum()),'largest',int(d.max()))
