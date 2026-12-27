import os, json, numpy as np
from PIL import Image
a=np.asarray(Image.open(os.path.expanduser('~/Work/poweros/build/meting/rand.png')).convert('RGB')).astype(int); R=json.load(open(os.path.expanduser('~/Work/poweros/build/meting/rand.json'))); T={}
for k,x,y,w,h in R:
    b=a[y:y+h,x:x+w]; mid=b[h//2,w//2]; bad=(np.abs(b-mid).max(2)>3).any(0); c=T.setdefault(k,[0,0,[],tuple(int(v) for v in mid)]); c[0]+=1
    if bad.any(): c[1]+=1; i=np.where(bad)[0]; c[2].append((x,w,'cols %s'%[int(v) for v in i[-4:]],'colour %s'%[int(v) for v in b[h//2,i[-1]]]))
for k,c in T.items(): print('%-20s %2d boxes, wrong %2d  colour %s %s'%(k,c[0],c[1],c[3],c[2][:3]))
