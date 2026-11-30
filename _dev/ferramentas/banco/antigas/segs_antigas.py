import sys,json,re
sys.path.insert(0,'/home/claude/antigas')
import pymupdf as fitz, recorta as R
B="/mnt/user-data/uploads/Desktop/Provas UFU/";D="/mnt/user-data/uploads/Downloads/"
PROVAS={'2012-2D1':B+'Prova UFU 2012 - Cancelada/PS 2012-2_Fase1Dia1_ProvaTipo1.pdf','2012-2D2':B+'Prova UFU 2012 - Cancelada/PS 2012-2_Fase1Dia2_ProvaTipo1.pdf',
'2013-2D1':B+'provas-gabaritos-1-fase-ufu-20132-51c8938be6ef3/PS20132_Prova_Fase1_Dia1.pdf','2013-2D2':B+'provas-gabaritos-1-fase-ufu-20132-51c8938be6ef3/PS20132_Prova_Fase1_Dia2.pdf',
'2011-2D1':D+'UFUQC_26931_prova.pdf','2011-2D2':D+'UFUQC_26932_prova.pdf'}
LANG={'ESPANHOL':'_esp','INGLÊS':'_ing','FRANCÊS':'_fra'}
keep={o['i'] for o in json.load(open('antigas.json'))}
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
