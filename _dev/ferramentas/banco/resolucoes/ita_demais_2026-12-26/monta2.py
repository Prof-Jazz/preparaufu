import json,re,sys
sys.path.insert(0,'/home/claude/ita/work')
from onde import O
D=sys.argv[1];G={};P={}
for a in range(2020,2028):
    import os
    fn=f'out/docx/ita{a}_{D}.json'
    if os.path.exists(fn):P.update(json.load(open(fn)))
F=json.load(open('out/ita.json'));F=F if isinstance(F,list) else list(F.values())
for q in F:
    if isinstance(q,dict) and q['i'] in P:G[q['i']]=q
json.dump({i:G[i] for i in G},open('work/sel_'+D+'.json','w'),ensure_ascii=False)
R={}
for f in sys.argv[2:]:
    for b in open(f).read().split('## ')[1:]:
        L=b.strip().split('\n');i=L[0];r=[];nota=''
        for l in L[1:]:
            if l.startswith('= '):r.append(['eq',l[2:]])
            elif l.startswith('@ '):nota=l[2:]
            else:r.append(l)
        if i in O and O[i][0]=='TOPO':r.insert(0,['img',i])
        elif i in O:
            k,fr=O[i];n=[j for j,x in enumerate(r) if (isinstance(x,str) and x.startswith(k)) or (k[:2]=='= ' and isinstance(x,list) and x[1].startswith(k[2:]))];assert len(n)==1,(i,n)
            j=n[0]
            if fr=='\0':j+=1
            elif fr:r[j]+=' '+fr
            assert isinstance(r[j],list) or r[j][-1] in '.)' or fr=='\0',(i,r[j])
            r.insert(j+1,['img',i])
        r.append(f"Resposta: alternativa {G[i]['g']}.")
        R[i]={'resp':G[i]['g'],'conf':'alta','r':r,'nota':nota,'obs':''}
json.dump(R,open('work/R_'+D+'.json','w'),ensure_ascii=False,indent=0)
n=sorted(sum(len(x.split()) if isinstance(x,str) else 0 for x in v['r']) for v in R.values())
print(len(R),set(P)-set(R),'palavras',n[0],n[len(n)//2],n[-1])
