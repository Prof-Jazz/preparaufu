"""Monta as inéditas dos cadernos com numeração por capítulo (extrai3.py: Matemática 1 e 3, dez. 2026).
Nível = A e B quando concordam; senão o desempate C. Tópico/subtópico do avaliador A.
ids I-<SIG>-<cap>-<n>; pacotes docx/ined_<SIG>_<cap>.json.
Uso: python3 pacotes3.py <pasta: q*.json, rev/A, rev/B, rev/C/niv.json> <q inicial>"""
import json,re,os,sys,glob,collections
P=sys.argv[1];Q0=int(sys.argv[2])
Q=[]
for f in sorted(glob.glob(P+'/q[0-9]*.json')): Q+=json.load(open(f))
A={};B={}
for f in glob.glob(P+'/rev/A/A_*.json'): A.update(json.load(open(f)))
for f in glob.glob(P+'/rev/B/B_*.json'): B.update(json.load(open(f)))
C=json.load(open(P+'/rev/C/niv.json')) if os.path.exists(P+'/rev/C/niv.json') else {}
EXC=set(json.load(open(P+'/rev/excluir.json'))) if os.path.exists(P+'/rev/excluir.json') else set()
Q.sort(key=lambda x:(x['arq'],x['cap'],x['n']))
os.makedirs(P+'/out/docx',exist_ok=True)
out=[];bund=collections.defaultdict(dict);seq=Q0;cont=collections.Counter()
for x in Q:
    k='%s-%02d-%02d'%(x['arq'],x['cap'],x['n'])
    if k in EXC: continue
    a,b=A[k]['n'],B[k]['n']
    n=a if a==b else C[k]['n']
    i='I-%s-%02d-%02d'%(x['arq'],x['cap'],x['n']);bd='ined_%s_%02d'%(x['arq'],x['cap'])
    bund[bd][i]={'x':x['x'],'img':x['img'],'m':False,'manual':True,'r':x['r']}
    tx=re.sub(r'[ \t]+',' ',x['txt']).strip()
    out.append({'i':i,'a':0,'p':'Inéditas','c':'','q':seq,'d':x['d'],'t':A[k]['t'],'s':A[k]['s'],'n':n,'g':x['g'],'k':0,'kt':'','x':tx,'b':bd,'bc':'I'})
    seq+=1;cont[n]+=1
for b,d in bund.items(): json.dump(d,open(P+'/out/docx/%s.json'%b,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(out,open(P+'/out/novas.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'questões',dict(cont),len(bund),'pacotes')
