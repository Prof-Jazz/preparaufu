import json,re,collections,sys,unicodedata
sys.path.insert(0,'tools');import aplica_lib as A,pymupdf as f
F=json.load(open('work/final.json'));fora=set(json.load(open('work/fora.json')));R={}
import glob
for fn in glob.glob('rev/res/res_*.json'): R.update(json.load(open(fn)))
C={}
for fn in glob.glob('rev/cls/A_*.json'): C.update(json.load(open(fn)))
ids=[k for k in F if k not in fora];print('sem revisão',[k for k in ids if k not in R],'sem cls',[k for k in ids if k not in C])
T=collections.defaultdict(set)
for l in open('rev/taxonomia.txt'):
    a,b=l.rstrip('\n').split(': ',1);T[a]=set(b.split('; '))
nov=collections.defaultdict(list)
for k in ids:
    c=C[k]
    if c['s'] not in T.get(f"{c['d']} > {c['t']}",()): nov[(c['d'],c['t'],c['s'])].append(k)
for k,v in nov.items(): print('NOVO',k,v)
sem=json.load(open('rev/sem_nivel.json'));print('nível A faltando',[k for k in sem if not C[k].get('n')])
print('PENDENTE',[ (k,v['obs'][:200]) for k,v in R.items() if isinstance(v,dict) and 'PENDENTE' in v.get('obs','')])
# palavras do PDF x final
def W(t): 
    t=unicodedata.normalize('NFKC',t).replace('\xad','').lower();t=re.sub(r'(\w)[-‐]\s*\n\s*(\w)',r'\1\2',t)
    return collections.Counter(re.findall(r'[a-záéíóúâêôãõçàñü]{4,}',re.sub(r'[-‐]','',t)))
def tx(x):
    x=re.sub(r'\{\{IMG[^}]*\}\}',' ',x);x=re.sub(r'<w:tab/>|</w:p>|</m:e>|</m:num>',' ',x);x=re.sub(r'<[^>]+>','',x)
    return x.replace('&amp;','&').replace('&lt;','<').replace('&gt;','>')
out=[]
for p in A.ANOS:
    Q=json.load(open(f'work/q{p}.json'));d=f.open(f'pdf/{p}.pdf')
    for n,v in Q.items():
        k=f'{p}_{int(n):02d}'
        if k in fora: continue
        t=''
        for a,b in v['reg'].items(): t+=d[int(a.split('|')[0])].get_text(clip=f.Rect(b)+(-3,-3,3,3))+'\n'
        a,b=W(t),W(tx(F[k]['x']));mais=b-a;fal=a-b
        L=re.findall(r'(?:^|\s)([A-E])\)',tx(F[k]['x']));alt=''.join(L[-5:]) if L else ''
        out.append((k,sum(fal.values()),list(fal)[:12],sum(mais.values()),list(mais)[:12],alt,len(F[k]['img'])))
json.dump(out,open('work/confere.json','w'),ensure_ascii=False)
print('sobra>1:');[print(' ',o[0],o[3],o[4]) for o in out if o[3]>1]
print('falta>4 sem imagem:');[print(' ',o[0],o[1],o[2]) for o in out if o[1]>4 and not o[6]]
print('alternativas:',[(o[0],o[5]) for o in out if o[5]!='ABCDE'])
