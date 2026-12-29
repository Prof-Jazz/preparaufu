"""Monta as 16 novas (Q.json, L.json) e as resoluções das 4 que já estavam no banco (R4.json)."""
import re,json,io,threading,http.server
from PIL import Image
from xml.sax.saxutils import escape
B='/home/claude/termos/'
SUP=dict(zip('¹²³⁴⁵','12345'))
def runs(t,sz=21):
    t=re.sub('[¹²³⁴⁵]+',lambda m:'^'+''.join(SUP[c] for c in m[0])+'^',t);o='';b=i=u=False;v=''
    for s in re.split(r'(\*\*|\*|~|\^|§)',t):
        if s=='**':b=not b
        elif s=='*':i=not i
        elif s=='§':u=not u
        elif s=='^':v='' if v else 'superscript'
        elif s:o+=f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>{"<w:b/>" if b else ""}{"<w:i/>" if i else ""}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{"<w:u w:val=%ssingle%s/>"%(chr(34),chr(34)) if u else ""}{f"<w:vertAlign w:val={chr(34)}{v}{chr(34)}/>" if v else ""}</w:rPr><w:t xml:space="preserve">{escape(s)}</w:t></w:r>'
    assert not(b or i or u or v),t;return o
P=lambda t,jc='both',sz=21,af=100,ind='':f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="{af}"/>{ind}<w:jc w:val="{jc}"/></w:pPr>{runs(t,sz)}</w:p>'
ALT=lambda l,t,af=0:f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="{af}"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/></w:pPr>{runs(l+")").replace("</w:t></w:r>","</w:t><w:tab/></w:r>")}{runs(t)}</w:p>'
G='Gramática em contexto';LP='Língua Portuguesa'
SB={'Termos':(LP,G,'Termos da oração'),'Coesão':(LP,'Coesão e coerência','Coesão referencial'),'Conectivos':(LP,'Coesão e coerência','Conectivos e relações de sentido'),'Período':(LP,G,'Período composto'),'Figuras':(LP,'Semântica e estilística','Figuras de linguagem'),'Classes':(LP,G,'Classes de palavras'),'Vozes':(LP,G,'Vozes verbais'),'Narrador':('Literatura','Teoria literária e gêneros','Foco narrativo e gêneros literários')}
M=open(B+'f.md').read()
def limpa(s):
    s=s.replace('---','—').replace(' -- ',' – ');s=re.sub(r'(?<=\s)--(?=[\s,])|^--(?= )','–',s,flags=re.M)
    s=re.sub(r'\\([\[\].\'"()*])',r'\1',s)
    return re.sub(r'\*\*\[([^\]]+)\]\{\.underline\}\*\*|\[([^\]]+)\]\{\.underline\}',lambda m:'§'+(m[1] or m[2])+'§',s)
DIR=re.compile(r'^(ROCHA, L|\(https?:|FERREIRA, I|\(Vagner|\(Ferreira|\(Celso|\(Manuel|\(José de|TOSTÃO|\(Disponível|\(GONTIJO|\(Fernando|Disponível em|ENGELKE|\(\*Contos|Rubem Braga)')
CEN=('Notícias falsas sobre covid exploraram','BUSCA DA PERF','CORRER E SONHAR','Separação','AO CREPÚSCULO, A')
def res(ls,g):
    r=[l for l in ls if not l.startswith('@ ')]+[f'Resposta: alternativa {g}.']+['**Observação da plataforma:** '+l[2:] for l in ls if l.startswith('@ ')]
    return r,''.join(f'<w:p><w:pPr><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="both"/></w:pPr>{runs(l)}</w:p>' for l in r)
Q={};L=[];R={}
for b in open('r.txt').read().split('## ')[1:]:
    ls=b.strip().split('\n');n,i,bc,a,g,nv,sb=ls[0].split();n=int(n);na=int(i[1])
    m=re.search(rf'# Questão {n:02d} --- (.*?)\n(.*?)\*\*Gabarito: ([A-E])\*\*',M,re.S);assert m[3]==g and m[1].endswith(a),(n,m[1])
    ps=[re.sub(r'\s*\n\s*',' ',p).strip() for p in re.split(r'\n\s*\n',limpa(m[2])) if p.strip()]
    e=[];alt=[]
    for p in ps:
        z=re.match(r'\*\*([A-E])\.\*\* ',p)
        if z:alt.append([p[z.end():]])
        elif alt:alt[-1].append(p)
        else:e.append(p)
    assert len(alt)==na,(n,len(alt))
    # ajustes de pontuação e de contagem (o texto do arquivo tem 7 parágrafos antes do último)
    TR={3:('Leia o texto','Leia o texto.'),8:('Leia o soneto do poeta português Manuel Maria Barbosa du Bocage','Leia o soneto do poeta português Manuel Maria Barbosa du Bocage.')}
    if n in TR:assert TR[n][0] in e;e[e.index(TR[n][0])]=TR[n][1]
    if n==5:e=[p.replace('(6º parágrafo)','(penúltimo parágrafo)') for p in e]
    if n==8:alt[1][0]+='.'
    if n==17:e=[p for p in e if not p.startswith('Texto para')]
    e=[p.replace('para responder à(s) questão(ões).','para responder à questão.').replace(', para responder às questões.','.') for p in e]
    x='';v=0;ver=n==8
    for p in e:
        nota=re.match(r'^[¹²³⁴⁵] ?\S+: ',p)
        if n==8 and p[0]!='(' and not nota and not p.startswith(('Leia','Na segunda')):
            v+=1;x+=P(p,'left',af=100 if v in(4,8,11,14) else 0,ind='<w:ind w:left="1700"/>')
        elif DIR.match(p):x+=P(p,'right',18)
        elif p.startswith(CEN) and len(p)<110:x+=P('**'+p+'**','center')
        elif nota:x+=P(p,'left',18,0 if p is not e[-1] else 100)
        else:x+=P(p)
    if n==8:assert v==14,v
    x+='<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr></w:p>'
    for k,t in enumerate(alt):
        x+=ALT('ABCDE'[k],t[0],0)
        for z in t[1:]:x+=P(z,af=80,ind='<w:ind w:left="397"/>')
    r,rx=res(ls[1:],g);Q[i]={'x':x,'img':{},'m':'','manual':1,'r':rx};R[i]=r;fs=[SB[z] for z in sb.split('+')]
    alt=[' → '.join(t) if n==10 else ' '.join(t) for t in alt]
    pl=re.sub(r'[*^§]','',' '.join(e+['ABCDE'[k]+') '+t for k,t in enumerate(alt)]))
    L.append({'i':i,'a':int(a),'p':'','c':'','q':int(i[-2:]),'d':fs[0][0],'t':fs[0][1],'s':fs[0][2],'n':nv,'g':g,'k':0,'kt':'','x':pl,'b':'tem_LP_termos','bc':bc,'na':na,'_x':fs[1:],'_e':e,'_alt':alt})
R4={}
for b in open('r4.txt').read().split('## ')[1:]:
    ls=b.strip().split('\n');i,g=ls[0].split();R[i],R4[i]=res(ls[1:],g)
for f,o in(('Q',Q),('L',L),('R',R),('R4',R4)):json.dump(o,open(f+'.json','w'),ensure_ascii=False)
json.dump([{'id':o['i'],'enunciado':o['_e'],'alternativas':dict(zip('ABCDE',o['_alt']))} for o in L],open('cego.json','w'),ensure_ascii=False,indent=1)
print(len(Q),len(R4),{k:sum(o['n']==k for o in L) for k in 'FMD'})
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=B+'rv',**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.5);pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for i,fr,k in [(i,v['x'],'q') for i,v in Q.items()]+[(i,v['r'],'r') for i,v in Q.items()]+[(i,v,'r') for i,v in R4.items()]:
        r=pg.evaluate('fr=>rend(fr)',{'x':fr,'img':{}});assert not r.get('erro'),r
        Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB').save(B+f'rv/{k}/{i}.jpg',quality=85)
        if r.get('ov'):print('largura',i,k)
    br.close()
