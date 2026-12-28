import re,subprocess,json
def seq(path):
    t=subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True).stdout;out=[]
    for ln in t.split('\n'):
        P=re.findall(r'(?<![\d])(\d{1,2})\s+(N\*?|[A-D])(?![a-zà-úA-Z])',ln)
        if P: out.append((int(P[0][0]),'N' if P[0][1][0]=='N' else P[0][1]))
    return out
D="/mnt/user-data/uploads/Downloads/"
for pre,f,ordem in (('2010-2D1','26895',None),('2010-2D2','26896',['esp','fra','ing']),('2011-1D1','26913',None)):
    g={};occ={}
    for n,a in seq(D+f'UFU_{f}g.pdf'):
        if not 1<=n<=60: continue
        k=occ.get(n,0);occ[n]=k+1
        key=(f'{n:02d}_{ordem[k]}' if k<3 else None) if ordem and 21<=n<=30 else (f'{n:02d}' if k==0 else None)
        if key: g.setdefault(key,a)
    M=json.load(open(f'out/{pre}.json'))
    for m in M: m['g']=g.get(m['i'].split('_',1)[1])
    json.dump(M,open(f'out/{pre}.json','w'),ensure_ascii=False)
    print(pre,len(g),'sem',[m['i'] for m in M if not m['g']],'anul',[m['i'] for m in M if m['g']=='N'],''.join(m['g'] or '?' for m in M))
T=json.load(open('taxonomia.json'));COD={'BIOLOGIA':'Biologia','FÍSICA':'Física','GEOGRAFIA':'Geografia','LÍNGUA PORTUGUESA':'Língua Portuguesa','LITERATURA':'Literatura','SOCIOLOGIA':'Sociologia','FILOSOFIA':'Filosofia','HISTÓRIA':'História','ESPANHOL':'Espanhol','INGLÊS':'Inglês','MATEMÁTICA':'Matemática','QUÍMICA':'Química'}
L={}
for pre in ('2010-2D1','2010-2D2','2011-1D1'):
    for m in json.load(open(f'out/{pre}.json')):
        if m['g']=='N': continue
        L.setdefault(COD[m['d']],[]).append({'id':m['i'],'gabarito_oficial':m['g'],'imagem':f"/home/claude/antigas/out/{m['i']}.jpg",'lado_a_lado':f"/home/claude/antigas/txt/{m['i']}.jpg",'texto':m['x']})
for d,q in L.items(): json.dump({'disciplina':d,'taxonomia':T.get(d),'questoes':q},open(f'lotes/{d}.json','w'),ensure_ascii=False,indent=1);print(d,len(q),bool(T.get(d)))
