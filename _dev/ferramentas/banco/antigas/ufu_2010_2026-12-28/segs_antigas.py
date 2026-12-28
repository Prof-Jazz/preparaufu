import sys,json,re
sys.path.insert(0,'/home/claude/antigas')
import pymupdf as fitz, recorta as R
D="/mnt/user-data/uploads/Downloads/"
PROVAS={'2010-2D1':D+'UFU_26895p.pdf','2010-2D2':D+'UFU_26896p.pdf','2011-1D1':D+'UFU_26913p.pdf'}
LANG={'ESPANHOL':'_esp','INGLÊS':'_ing','FRANCÊS':'_fra'}
import glob
keep={m['i'] for f in glob.glob('out/20*.json') for m in json.load(open(f))}
seg={}
for pre,fn in PROVAS.items():
    d=fitz.open(fn);P=R.analisa(d)
    xs0=[];xs1=[]
    for pg in d:
        for b,t,sz in R.linhas(pg):
            if 9<=sz<=12.5 and len(t)>40: xs0.append(b[0]);xs1.append(b[2])
    xs0.sort();xs1.sort();X0=xs0[len(xs0)//20];X1=xs1[-len(xs1)//50]
    for n,dd,pt in R.recorta(d,P):
        i=f'{pre}_{n:02d}'+LANG.get(dd,'')
        if i in keep: seg[i]={'file':fn,'X0':X0,'X1':X1,'segs':[[pi,r.y0,r.y1] for pi,r in pt]}
    print(pre,round(X0),round(X1))
print(len(seg),len(keep))
json.dump(seg,open('segs_antigas.json','w'))
