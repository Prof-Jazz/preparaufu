import json,io,base64,numpy as np
from PIL import Image,ImageDraw
F=json.load(open('work/final.json'));fora=set(json.load(open('work/fora.json')))
L=[]
for k,v in F.items():
    if k in fora: continue
    for f,u in v['img'].items():
        im=Image.open(io.BytesIO(base64.b64decode(u.split(',',1)[1]))).convert('L');a=np.asarray(im)<140
        if a.shape[0]<30 or a.shape[1]<30: continue
        b={'topo':a[:2].any(0),'pé':a[-2:].any(0),'esq':a[:,:2].any(1),'dir':a[:,-2:].any(1)}
        g=np.asarray(im)<250
        foto=(np.asarray(im)<235).mean()>0.5
        s={n:round(float(x.mean()),3) for n,x in b.items() if 0.002<x.mean()<0.45}
        if s and not foto: L.append((k,f,s,im.size))
print(len(L));json.dump(L,open('work/bordas.json','w'))
from collections import Counter
print(Counter(n for l in L for n in l[2]))
