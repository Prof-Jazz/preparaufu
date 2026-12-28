import json,glob,os,re,io,base64,collections,sys
sys.path.insert(0,'/home/claude/ufu')
from PIL import Image
import mathx, band as BD
from extract import para
mathx.SYM['\\ ']=' ';mathx.SYM['\\!']=''
seg=json.load(open('segs_antigas.json'));BD.SEG.update(seg)
C=json.load(open('conv.json'));FORA=set(json.load(open('fora.json')));N3=json.load(open('resC/res_1.json'))
T=json.load(open('taxonomia.json'))
COD={'Biologia':'BIO','Física':'FIS','Geografia':'GEO','Língua Portuguesa':'LP','Literatura':'LIT','Sociologia':'SOC','Filosofia':'FIL','História':'HIS','Espanhol':'ESP','Inglês':'ING','Matemática':'MAT','Química':'QUI'}
def uri(p):
    b=open(p,'rb').read();im=Image.open(io.BytesIO(b));return ('data:image/png;base64,'+base64.b64encode(b).decode(),im.size)
def sz(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',',1)[1]))).size
out=[];pk={};falta=[];erros=[]
for f in sorted(glob.glob('lotes/*.json')):
    d=os.path.basename(f)[:-5];A=json.load(open(f'resA/{d}.json'));B=json.load(open(f'resB/{d}.json'));R=json.load(open(f'resT/res_{d}.json'))
    for q in json.load(open(f))['questoes']:
        i=q['id']
        if i in FORA: continue
        a,b=A[i],B[i];na,nb=a['n'],b['n'];n=na
        if na!=nb: v=[na,nb,N3[i][0]];n=collections.Counter(v).most_common(1)[0];n=n[0] if n[1]>1 else 'M'
        if a['s'] not in T[d].get(a['t'],[]): erros.append((i,'taxonomia',a['t'],a['s']))
        r=R.get(i)
        if r is None: falta.append(i);continue
        c=C[i]
        try:
            if r=='ok':
                assert not c['m'] and c['x'];x,img=c['x'],c['img']
            else:
                figs={k:(u,sz(u)) for k,u in c['img'].items() if isinstance(u,str)}
                for k,an in (r.get('ancoras') or {}).items(): figs[k]=BD.band(i,*an)
                bl=r['blocos']
                if i=='2011-1D1_12':
                    bl=bl[:2];
                    for L in 'ABCD': figs['f'+L]=uri(f'figs/{i}_{L}.png')
                    bl=bl+[['altimgs',[[L,'f'+L,145] for L in 'ABCD']]]
                xs=[];buf=[]
                def flush():
                    if buf: xs.append(mathx.build(list(buf),figs));buf.clear()
                for t,v in bl:
                    if t=='item' and re.match(r'^(VI|IV|V|III|II|I|\d) [-–] ',v):
                        flush();mk,_,tx=v.split(' ',2);xs.append(para('item',mathx.runs(mk+' -')+mathx.TAB+mathx.runs(tx)))
                    else: buf.append((t,tuple(v) if t in('fig','nl') else v))
                flush();x=''.join(xs);usad=set(re.findall(r'\{\{IMG:(\w+):',x));img={k:v[0] for k,v in figs.items() if k in usad}
            assert set(re.findall(r'\{\{IMG:(\w+):',x))<=set(img)
        except Exception as e: erros.append((i,repr(e)[:200]));continue
        b_=i.split('_')[0]+'_'+COD[d];pk.setdefault(b_,{})[i]={'x':x,'img':img,'m':False,'manual':r!='ok'}
        tx=re.sub(r'[ \t]+',' ',q['texto']);tx=re.sub(r'\n\s*\n+','\n\n',tx).strip()
        out.append({'i':i,'a':int(i[:4]),'p':i.split('_')[0],'c':'1º dia' if 'D1' in i else '2º dia','q':int(i.split('_')[1]),'d':d,'t':a['t'],'s':a['s'],'n':n,'g':q['gabarito_oficial'],'k':0,'kt':'','x':tx,'b':b_})
out.sort(key=lambda o:(o['a'],o['p'],o['q'],o['i']))
os.makedirs('docx',exist_ok=True)
for b,v in pk.items(): json.dump(v,open(f'docx/{b}.json','w'),separators=(',',':'))
json.dump(out,open('novas.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'pacotes',len(pk),'falta',falta,'erros',erros);print(collections.Counter(o['n'] for o in out),collections.Counter(o['d'] for o in out))
