import json,re,collections,sys,unicodedata
sys.path.insert(0,'tools');import aplica_lib as A,pymupdf as f
F=json.load(open('work/final.json'))
def nz(t): return unicodedata.normalize('NFKC',t).replace('\xad','').lower()
def tx(x):
    x=re.sub(r'\{\{IMG[^}]*\}\}',' ',x);x=re.sub(r'<w:tab/>|</w:p>|</m:num>|</m:r>',' ',x);x=re.sub(r'<[^>]+>','',x)
    return nz(x.replace('&amp;','&').replace('&lt;','<').replace('&gt;','>'))
for p in A.ANOS:
    Q=json.load(open(f'work/q{p}.json'));d=f.open(f'pdf/{p}.pdf')
    ns=sorted(int(n) for n in Q);col={n:re.sub(r'[\W_]','',tx(F[f'{p}_{n:02d}']['x'])) for n in ns}
    for n in ns:
        v=Q[str(n)];k=f'{p}_{n:02d}';t=''
        for a,b in v['reg'].items(): t+=d[int(a.split('|')[0])].get_text(clip=f.Rect(b)+(-2,-2,2,2))+'\n'
        t=re.sub(r'-\s*\n\s*','',nz(t));viz=''.join(col.get(m,'') for m in(n-2,n-1,n,n+1,n+2,n+200,n-200))
        w=[x for x in re.findall(r'[a-záéíóúâêôãõçàñü]{4,}|\d+(?:[.,]\d+)*',t) if x!='enem' and 'enem' not in x]
        fal=[x for x in w if re.sub(r'[\W_]','',x) not in viz]
        # partidas pela borda do recorte
        fal=[x for x in fal if not any(x[j:] in viz and len(x)-j>=4 or x[:-j] in viz and len(x)-j>=4 for j in range(1,3))]
        if len([x for x in fal if x[0].isalpha()])>2 or (not F[k]['img'] and fal): print(k,'IMG' if F[k]['img'] else '',fal[:16],len(fal))
