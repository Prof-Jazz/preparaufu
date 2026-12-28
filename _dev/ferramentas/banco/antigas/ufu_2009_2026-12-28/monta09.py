import re,json,sys,io,base64,os
sys.path.insert(0,'/home/claude/re2/work')
from rlib import build as RB
import mathx
from extract import para
md=open('u.md').read()
md=re.sub(r'\\([\[\].!()\'"*_-])',r'\1',md).replace('\\...','...').replace('\\','')
md=md.replace('---','—').replace('--','–');md=re.sub(r'"([^"\n]+)"',r'“\1”',md)
# correções da curadoria: n -> lista de parágrafos (as demais usam a resolução do arquivo)
FIX=json.load(open('fix.json'));NOTA=json.load(open('nota.json'));CL=json.load(open('cl.json'))
sup={'¹':'^{1}','²':'^{2}','³':'^{3}'}
O=[];PK={};RES={}
d=None
for bloco in re.split(r'\n(?=#+ )',md):
    h=bloco.split('\n',1)[0]
    if re.match(r'# (Filosofia|Sociologia|Espanhol)',h): d=h[2:].strip();continue
    m=re.match(r'## Questão (\d+)',h)
    if not m: continue
    n=int(m.group(1));corpo=bloco.split('\n',1)[1]
    enun,res=corpo.split('**Resolução**');g=re.search(r'\*\*Gabarito: ([A-D])\*\*',enun).group(1);enun=enun[:enun.index('**Gabarito')]
    B=[];X=[]
    for p in [q.strip() for q in enun.split('\n\n') if q.strip()]:
        p=re.sub(r'\s*\n\s*',' ',p)
        for a,b in sup.items(): p=p.replace(a,b)
        X.append(re.sub(r'\*\*|\^\{(\d)\}',lambda z:z.group(1) or '',p))
        ma=re.match(r'\*\*([A-D])\.\*\* (.*)',p);mi=re.match(r'(VI|IV|V|III|II|I|\d) - (.*)',p)
        if ma: B.append(('alt',ma.group(1)+' '+ma.group(2)));X[-1]=ma.group(1)+') '+ma.group(2)
        elif mi: B.append(('ITEM',mi.groups()))
        elif p.startswith('**Texto 1'): B.append(('ctr','**Ahorra agua sin esfuerzo**'));X[-1]='Ahorra agua sin esfuerzo'
        elif p.startswith('**Albañiles'): B.append(('ctr',p))
        elif p=='Manuel Fernández': B.append(('ref',p))
        elif re.match(r'(El Mundo|Diario de Córdoba),|[A-ZÇÃÁÉÍÓÚ]{4,}, [A-Z]|De Magistro',p):
            B.append(('ref',re.sub(r'(Metafísica|De Magistro|Iniciação à história da filosofia: dos pré-socráticos a Wittgenstein|Filosofando|Convite à Filosofia|Sociologia|El Mundo|Diario de Córdoba)',r'\\it{\1}',p,count=1)))
        else: B.append(('pi',p.replace('**incorreta**','**INCORRETA**')))
    xs=[]
    for t,v in B:
        if t=='ITEM': xs.append(para('item',mathx.runs(v[0]+' -')+mathx.TAB+mathx.runs(v[1])))
        else: xs.append(mathx.build([(t,v)],{}))
    x=''.join(xs)
    if str(n) in FIX: r=FIX[str(n)]
    else: r=[re.sub(r'\s*\n\s*',' ',q.strip()) for q in res.split('\n\n') if q.strip() and not q.strip().startswith('Observação')]
    r=list(r)+[f'Resposta: alternativa {g}.']
    if NOTA.get(str(n)): r.append('**Observação da plataforma:** '+NOTA[str(n)])
    i=f'2009_{n:02d}';t,s,nv=CL[str(n)];cod={'Filosofia':'FIL','Sociologia':'SOC','Espanhol':'ESP'}[d];b='2009_'+cod
    O.append({'i':i,'a':2009,'p':'2009','c':'','q':n,'d':d,'t':t,'s':s,'n':nv,'g':g,'k':0,'kt':'','x':'\n'.join(X),'b':b})
    PK.setdefault(b,{})[i]={'x':x,'img':{},'m':False,'manual':True,'r':RB(r)};RES[i]=r
T=json.load(open('/home/claude/antigas2/taxonomia.json'))
for o in O:
    assert o['s'] in T[o['d']][o['t']],o['i'];assert len(re.findall(r'(?m)^[A-D]\) ',o['x']))==4,o['i']
json.dump(O,open('novas.json','w'),ensure_ascii=False);json.dump(PK,open('pk.json','w'),ensure_ascii=False);json.dump(RES,open('res.json','w'),ensure_ascii=False,indent=1)
print(len(O),''.join(o['g'] for o in O))
