import re,json,sys,base64,io
sys.path.insert(0,'/home/claude/ita/work')
from rlib import build
import mathx
from PIL import Image
B='/home/claude/odv/'
T=open(B+'o.txt').read()
RP='<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>%s<w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr>'
from xml.sax.saxutils import escape
def run(t,it=False,sz=21):
    o=''
    for k,s in enumerate(re.split(r'(Metallosphaera sedula|Monera|Archaea|Bacteria)',t) if it else [t]):
        if s:o+='<w:r>'+RP%('<w:i/>' if it and s=='Metallosphaera sedula' else '',sz,sz)+f'<w:t xml:space="preserve">{escape(s)}</w:t></w:r>'
    return o
P=lambda t,jc='both',sz=21,af=100:f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="{af}"/><w:jc w:val="{jc}"/></w:pPr>{run(t,True,sz) if not t.startswith("{{") else t}</w:p>'
ALT=lambda l,t:f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/></w:pPr><w:r>{RP%("",21,21)}<w:t xml:space="preserve">{l})</w:t><w:tab/></w:r>{run(t)}</w:p>'
SUB={'1':'a','2':'t'}
IMG={5:(1,295,443),6:(2,402,241),7:(3,421,366),18:(4,253,420)}
Q={};L=[];R={}
for b in open(B+'work/r.txt').read().split('## ')[1:]:
    ls=b.strip().split('\n');n,i,bc,a,g,nv=ls[0].split();n=int(n)
    m=re.search(rf'^{n}\. \((.*?)\) (.*?)\nResposta da questão {n}:\n+\[([A-E])\]',T,re.S|re.M);assert m and m[3]==g,(n,m and m[3])
    c=m[2].strip();j=re.search(r'^a\) ',c,re.M).start();e,al=c[:j],c[j:]
    e=[re.sub(r'\s*\n\s*',' ',p).strip() for p in re.split(r'\n\s*\n',e) if p.strip()]
    if n==18:e=[' '.join(e[:e.index('[]')])]+e[e.index('[]'):] 
    alt=[re.sub(r'\s*\n\s*',' ',x).strip() for x in re.split(r'^[a-e]\) ',al,flags=re.M)[1:]];assert len(alt)==int(i[1]),(n,len(alt))
    x='';img={}
    for p in e:
        if p=='[]':
            k,w,h=IMG[n];im=Image.open(B+f'x/word/media/image{k}.png');bg=Image.new('RGB',im.size,'#fff');bg.paste(im,mask=im.split()[3]);bg=bg.resize((w*2,h*2),Image.LANCZOS);o=io.BytesIO();bg.save(o,'PNG',optimize=True)
            img['f1']='data:image/png;base64,'+base64.b64encode(o.getvalue()).decode();x+=P('{{IMG:f1:%d:%d}}'%(w*9525,h*9525),'center')
        elif re.match(r'\((www|KUCH)|Disponível em',p):x+=P(p,'right',18)
        else:x+=P(p)
    x+='<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr></w:p>'+''.join(ALT('ABCDE'[k],t) for k,t in enumerate(alt))
    r=[l for l in ls[1:] if not l.startswith('@ ')]+[f'Resposta: alternativa {g}.']+['**Observação da plataforma:** '+l[2:] for l in ls[1:] if l.startswith('@ ')]
    Q[i]={'x':x,'img':img,'m':'','manual':1,'r':build(r)};R[i]=r
    q=sum(1 for o in L if o['bc']==bc and o['a']==int(a))+1
    L.append({'i':i,'a':int(a),'p':'','c':'','q':q,'d':'Biologia','t':'Genética e evolução','s':'Evolução' if n==9 else 'Origem da vida','n':nv,'g':g,'k':0,'kt':'','x':' '.join([p for p in e if p!='[]']+['ABCDE'[k]+') '+t for k,t in enumerate(alt)]),'b':'tem_BIO_origem_da_vida','bc':bc,'na':len(alt)})
json.dump(Q,open(B+'work/Q.json','w'),ensure_ascii=False);json.dump(L,open(B+'work/tematicas.json','w'),ensure_ascii=False);print(len(Q),[ (o['i'],o['g']) for o in L])
from playwright.sync_api import sync_playwright
import http.server,threading
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=B+'rv',**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.5);pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for i,v in Q.items():
        for k in('x','r'):
            r=pg.evaluate('fr=>rend(fr)',{'x':v[k],'img':v['img']});assert not r.get('erro'),r
            Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB').save(B+f'rv/{"q" if k=="x" else "r"}/{i}.jpg',quality=85)
            if r.get('ov'):print('largura',i,k)
    br.close()
