"""Monta as inéditas dos cadernos novos (extrai2.py): QEL, QSO (Química) e HG1–HG3 (História e Geopolítica).
Nível final = A e B quando concordam; senão, o desempate C (se C ficar fora dos dois, M).
Tópico e subtópico do avaliador A. Saída: out2/novas.json (entradas a acrescentar ao ineditas.json) e out2/docx/ined_<SIG>_01.json.
Uso: python3 pacotes2.py <pasta com q.json, nivA.json, nivB.json, nivC.json> <q inicial>"""
import json,re,os,sys,collections
P=sys.argv[1];Q0=int(sys.argv[2])
Q=json.load(open(P+'/q.json'));A=json.load(open(P+'/nivA.json'));B=json.load(open(P+'/nivB.json'));C=json.load(open(P+'/nivC.json'))
ORD=['QEL','QSO','HG1','HG2','HG3']
Q.sort(key=lambda x:(ORD.index(x['arq']),int(x['n'])))
os.makedirs(P+'/out2/docx',exist_ok=True)
out=[];bund=collections.defaultdict(dict);seq=Q0;cont=collections.Counter()
for x in Q:
    k='%s-%02d'%(x['arq'],int(x['n']))
    a,b=A[k]['n'],B[k]['n']
    n=a if a==b else (C[k]['n'] if C[k]['n'] in (a,b) else 'M')
    i='I-%s-01-%02d'%(x['arq'],int(x['n']));bd='ined_%s_01'%x['arq']
    bund[bd][i]={'x':x['x'],'img':x['img'],'m':False,'manual':True,'r':x['r']}
    tx=re.sub(r'[ \t]+',' ',x['txt']).strip()
    out.append({'i':i,'a':0,'p':'Inéditas','c':'','q':seq,'d':x['d'],'t':A[k]['t'],'s':A[k]['s'],'n':n,'g':x['g'],'k':0,'kt':'','x':tx,'b':bd,'bc':'I'})
    seq+=1;cont[(x['d'],n)]+=1
for b,d in bund.items(): json.dump(d,open(P+'/out2/docx/%s.json'%b,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(out,open(P+'/out2/novas.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'questões',dict(cont))
for f in sorted(os.listdir(P+'/out2/docx')): print(f,'%.1f MB'%(os.path.getsize(P+'/out2/docx/'+f)/1e6))
