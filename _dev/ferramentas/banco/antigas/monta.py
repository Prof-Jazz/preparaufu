import json,glob,os,re,collections
L={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('lotes/*.json')}
C={}
for f in glob.glob('resC/res_*.json'): C.update(json.load(open(f)))
X={}
for f in glob.glob('out/20*.json'):
    for m in json.load(open(f)): X[m['i']]=m
EXTRA_EXCL={'2011-2D1_28':'legenda dos mapas ilegível','2013-2D1_29':'gabarito oficial (C) incorreto; correta seria D'}
out=[];excl=[];falta=[]
for d,lote in L.items():
    A=json.load(open(f'resA/{d}.json'));B=json.load(open(f'resB/{d}.json'))
    for q in lote['questoes']:
        i=q['id'];a=A[i];b=B[i]
        if a['status']=='excluir' or i in EXTRA_EXCL:
            excl.append((d,i,EXTRA_EXCL.get(i) or a['motivo'])); continue
        na,nb=a['n'],b['n']
        if na==nb: n=na
        elif i in C:
            v=[na,nb,C[i][0]];c=collections.Counter(v).most_common(1)[0]
            n=c[0] if c[1]>=2 else 'M'
        else: falta.append(i); n=None
        m=X[i];num=int(i.split('_')[1])
        x=re.sub(r'[ \t]+',' ',m['x']);x=re.sub(r'\n\s*\n+','\n\n',x).strip()
        out.append({'i':i,'a':int(i[:4]),'p':i.split('_')[0],'c':'1º dia' if 'D1' in i else '2º dia','q':num,'d':d,'t':a['t'],'s':a['s'],'n':n,'g':m['g'],'k':0,'kt':'','x':x,'b':''})
out.sort(key=lambda o:(o['a'],o['p'],o['q'],o['i']))
json.dump(out,open('antigas.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(excl,open('excluidas.json','w'),ensure_ascii=False,indent=1)
print('ficam',len(out),'excluídas',len(excl),'sem nível',len(falta))
print(collections.Counter(o['a'] for o in out));print(collections.Counter(o['n'] for o in out))
print(collections.Counter(o['d'] for o in out))
T=json.load(open('taxonomia.json'))
novos=sorted({(o['d'],o['t'],o['s']) for o in out if o['s'] not in T.get(o['d'],{}).get(o['t'],{})})
print('subtópicos novos/fora da taxonomia:',novos)
