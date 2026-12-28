import re,json,sys,base64,io
sys.path.insert(0,'/home/claude/preparaufu/_dev/ferramentas/banco/oficiais')
import mathx
from PIL import Image
from xml.sax.saxutils import escape
B='/home/claude/fung/'
SUBS={'₂':'2','₅':'5','₃':'3'};SUP={'⁺':'+'}
def runs(t,sz=21,bold=False):
    t=''.join('~%s~'%SUBS[c] if c in SUBS else '^%s^'%SUP[c] if c in SUP else c for c in t);o='';b=i=False;v=''
    for s in re.split(r'(\*\*|\*|~|\^)',t):
        if s=='**':b=not b
        elif s=='*':i=not i
        elif s=='~':v='' if v else 'subscript'
        elif s=='^':v='' if v else 'superscript'
        elif s:o+=f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>{"<w:b/>" if b or bold else ""}{"<w:i/>" if i else ""}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{f"<w:vertAlign w:val=%s/>"%chr(34)+v+chr(34) if 0 else (f"<w:vertAlign w:val={chr(34)}{v}{chr(34)}/>" if v else "")}</w:rPr><w:t xml:space="preserve">{escape(s)}</w:t></w:r>'
    assert not(b or i or v),t;return o
mathx.runs=lambda t,size=21,bold=False,**k:runs(t,size,bold)
P=lambda t,jc='both',sz=21,af=100:f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="{af}"/><w:jc w:val="{jc}"/></w:pPr>{t if t.startswith("{{") else runs(t,sz)}</w:p>'
ALT=lambda l,t:f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/></w:pPr>{runs(l+")").replace("</w:t></w:r>","</w:t><w:tab/></w:r>")}{runs(t)}</w:p>'
SB={'Fungos':('Microbiologia e saúde','Fungos e líquens'),'Bioquímica':('Citologia e bioquímica','Bioquímica'),'Membrana':('Citologia e bioquímica','Membrana e transporte'),'Sucessão':('Ecologia','Sucessão ecológica'),'Relações':('Ecologia','Relações ecológicas'),'Impactos':('Ecologia','Impactos ambientais'),'Evolução':('Genética e evolução','Evolução'),'Diversidade':('Botânica','Diversidade e ciclos de vida vegetais')}
IMG={2:(2,230),10:(4,430),18:(5,350),21:(6,330)}
M=open(B+'f.md').read()
def limpa(s):
    s=s.replace(' -- ',' – ').replace(' --- ',' – ');s=re.sub(r'\\\n','\n\n',s);s=re.sub(r'\\([\[\].\'"()])',r'\1',s);return s
def bloco(n):
    m=re.search(rf'## Questão {n:02d} --- (.*?)\n(.*?)\*\*Gabarito: ([A-E])\*\*',M,re.S);return m[1].strip(),m[2],m[3]
DIR=[r'^\(?https?:',r'^Disponível em',r'^Fusariose em',r'^AMABIS',r'^Cedric',r'^Hélio Sch',r'^Nature\.',r'^\(http',r'^\(Disponível']
Q={};L=[];R={}
for b in open('r.txt').read().split('## ')[1:]:
    ls=b.strip().split('\n');n,i,bc,a,g,nv,sb=ls[0].split();n=int(n);tit,c,gg=bloco(n);assert gg==g and str(a) in tit,(n,gg,g)
    c=limpa(c);tb='';na=int(i[1])
    if n==28:
        e=['O quadro abaixo lista características que diferenciam os reinos dos fungos, das plantas e dos animais, quanto ao tipo e ao número de células e quanto à forma de nutrição de seus integrantes.','[TB]','Com relação a essas características, os seres vivos que compõem o reino dos fungos estão indicados em:']
        T=[['Característica','I','II','III'],['Tipo de célula','Exclusivamente procarióticos','Maioria eucarióticos','Exclusivamente eucarióticos'],['Número de células','Exclusivamente unicelulares','Unicelulares ou pluricelulares','Exclusivamente pluricelulares'],['Forma de nutrição','Exclusivamente heterotróficos','Autotróficos ou heterotróficos','Exclusivamente autotróficos']]
        tb=mathx.table(T);alt=[f'Tipo de célula: {x[0]}; número de células: {x[1]}; forma de nutrição: {x[2]}.' for x in(('I','III','II'),('II','III','I'),('III','II','I'),('III','I','II'),('II','II','III'))]
    else:
        ps=[re.sub(r'\s*\n\s*',' ',p).strip() for p in re.split(r'\n\s*\n',c) if p.strip()];ps=[p for p in ps if not p.startswith('Fonte consultada')]
        alt=[re.sub(r'^\*\*[A-E]\.\*\* ','',p) for p in ps if re.match(r'\*\*[A-E]\.\*\*',p)];e=[p for p in ps if not re.match(r'\*\*[A-E]\.\*\*',p) and 'QUESTÃO(ÕES)' not in p]
        e=['[IMG]' if p.startswith('![') else p for p in e]
        if n==2:e=[p for p in e if not p.startswith('Fusariose em')];k=e.index('[IMG]');e.insert(k+1,'Fusariose em vegetais. Disponível em: https://agronegocio.insumoagricola.com.br/')
    e=[re.sub(r"\bd'água\b","d’água",p) for p in e];assert len(alt)==na,(n,len(alt))
    x='';img={}
    for p in e:
        if p=='[TB]':x+=tb
        elif p=='[IMG]':
            k,w=IMG[n];im=Image.open(B+f'x/word/media/image{k}.png').convert('RGB');h=round(w*im.height/im.width);o=io.BytesIO();im.save(o,'PNG',optimize=True)
            img['f1']='data:image/png;base64,'+base64.b64encode(o.getvalue()).decode();x+=P('{{IMG:f1:%d:%d}}'%(w*9525,h*9525),'center')
        elif any(re.match(z,p) for z in DIR):x+=P(p,'right',18)
        elif re.match(r'^\*\*[^*]+\*\*$',p):x+=P(p,'center')
        elif n==25 and p.startswith('*Biod'):x+=P(p,'center')
        elif n==27 and re.match(r'^(\d.*\.|8 gemas\.)$',p) and len(p)<45:x+=P(p,af=0)
        elif p.startswith('(') and 'Adaptado' in p or re.match(r'^\(http',p):x+=P(p,'right',18)
        else:x+=P(p)
    x+='<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr></w:p>'+''.join(ALT('ABCDE'[k],t) for k,t in enumerate(alt))
    r=[l for l in ls[1:] if not l.startswith('@ ')]+[f'Resposta: alternativa {g}.']+['**Observação da plataforma:** '+l[2:] for l in ls[1:] if l.startswith('@ ')]
    rx=''.join(f'<w:p><w:pPr><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="{"center" if l.startswith("[ctr] ") else "both"}"/></w:pPr>{runs(l.replace("[ctr] ",""))}</w:p>' for l in r)
    Q[i]={'x':x,'img':img,'m':'','manual':1,'r':rx};R[i]=r;fs=[SB[z] for z in sb.split('+')]
    pl=re.sub(r'[*~^]','',' '.join([p for p in e if p[0]!='[']+['ABCDE'[k]+') '+t for k,t in enumerate(alt)]))
    L.append({'i':i,'a':int(a),'p':'','c':'','q':int(i[-2:]),'d':'Biologia','t':fs[0][0],'s':fs[0][1],'n':nv,'g':g,'k':0,'kt':'','x':pl,'b':'tem_BIO_fungos','bc':bc,'na':na,'_x':fs[1:],'_e':e,'_alt':alt})
json.dump(Q,open('Q.json','w'),ensure_ascii=False);json.dump(L,open('L.json','w'),ensure_ascii=False);json.dump(R,open('R.json','w'),ensure_ascii=False,indent=0)
print(len(Q),{k:sum(o['n']==k for o in L) for k in 'FMD'})
from playwright.sync_api import sync_playwright
import http.server,threading
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=B+'rv',**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.5);pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for i,v in Q.items():
        for k in('x','r'):
            r=pg.evaluate('fr=>rend(fr)',{'x':v[k],'img':v['img']});assert not r.get('erro'),r
            Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB').save(B+f'rv/{"q" if k=="x" else "r"}/{i}.jpg',quality=85)
            if r.get('ov'):print('largura',i,k)
    br.close()
