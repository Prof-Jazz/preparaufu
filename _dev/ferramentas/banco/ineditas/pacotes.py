import json,re,os,collections
Q=json.load(open('q.json'))
EXCLUI={'I-FIL-01-16'}|set(json.load(open('oficiais_sem_marca.json')))  # enunciado incompleto no caderno (faltam asserções I, II e IV); retirada a pedido do Prof. Jazz
Q=[x for x in Q if x.get('i') not in EXCLUI]
os.makedirs('out/docx',exist_ok=True)
import glob
from xml.sax.saxutils import escape as _e
NIV=json.load(open('nivel/nivel_final.json'))
HR={k:v['r'] for f in sorted(glob.glob('hist/res/*.json')) for k,v in json.load(open(f)).items()}
for f in sorted(glob.glob('hist/revres/*.json')):
    for k,v in json.load(open(f)).items():
        if not v.get('ok') and v.get('correcao'): HR[k]=v['correcao']
def _par(t): return '<w:p><w:pPr><w:spacing w:after="80"/><w:jc w:val="both"/></w:pPr><w:r><w:t xml:space="preserve">'+_e(t)+'</w:t></w:r></w:p>'
for x in Q:
    if x['arq']=='HIS1' and x['i'] in HR: x['r']=_par(HR[x['i']])
B=[];bund=collections.defaultdict(dict);seq=0
ORD=['FIL','SOC','HIS1','BIO3','BIO4','QUI13','QUI2','FIS1','FIS2','GEO1','GEO2']
Q.sort(key=lambda x:(ORD.index(x['arq']),x['cap'],x['n']))
for x in Q:
    seq+=1
    i='I-%s-%02d-%02d'%(x['arq'],x['cap'],x['n']); x['i']=i
    b='ined_%s_%02d'%(x['arq'],x['cap'])
    bund[b][i]={'x':x['x'],'img':x['img'],'m':False,'manual':True,'r':x['r']}
    tx=re.sub(r'[ \t]+',' ',x['txt']).strip()
    B.append({'i':i,'a':0,'p':'Inéditas','c':'','q':seq,'d':x['d'],'t':x['t'],'s':x['s'],'n':NIV[x['i']],'g':x['g'],'k':0,'kt':'','x':tx,'b':b,'bc':'I'})
for b,d in bund.items(): json.dump(d,open('out/docx/%s.json'%b,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(B,open('out/ineditas.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(Q,open('q.json','w'),ensure_ascii=False)
s=[os.path.getsize('out/docx/'+f) for f in os.listdir('out/docx')]
print(len(B),len(bund),'pacotes; maior %.1f MB; total %.1f MB; ineditas.json %.1f MB'%(max(s)/1e6,sum(s)/1e6,os.path.getsize('out/ineditas.json')/1e6))
