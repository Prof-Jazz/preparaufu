import sys,json,glob,io,base64,re
sys.path.insert(0,'/home/claude/ufu')
from PIL import Image
import mathx, band as BD
mathx.SYM['\\ ']=' ';mathx.SYM['\\!']=''
seg=json.load(open('segs_antigas.json'));BD.SEG.update(seg)
C=json.load(open('conv.json'));Q=json.load(open('antigas.json'))
R={}
for f in sorted(glob.glob('resT/res_*.json')): R.update(json.load(open(f)))
for f in sorted(glob.glob('resF/res_*.json'))+['resF/res_butter.json']:
    for k,v in json.load(open(f)).items():
        if v!='ok': R[k]=v
BUT=json.load(open('butter_B.json'))
COD={'Biologia':'BIO','Física':'FIS','Geografia':'GEO','Língua Portuguesa':'LP','Literatura':'LIT','Sociologia':'SOC','Filosofia':'FIL','História':'HIS','Espanhol':'ESP','Inglês':'ING','Matemática':'MAT','Química':'QUI'}
def sz(u):
    im=Image.open(io.BytesIO(base64.b64decode(u.split(',',1)[1])));return im.size
out={};falta=[];erros=[]
for o in Q:
    i=o['i'];r=R.get(i);c=C[i]
    if r is None: falta.append(i);continue
    try:
        if r=='ok':
            if c['m'] or not c['x']: raise ValueError('ok sem texto')
            x,img,man=c['x'],c['img'],False
        else:
            figs={k:(u,sz(u)) for k,u in c['img'].items() if isinstance(u,str)}
            for k,a in (r.get('ancoras') or {}).items(): figs[k]=BD.band(i,*a)
            if any(t=='fig' and v[0]=='B' for t,v in r['blocos']): figs['B']=(BUT['uri'],tuple(BUT['size']))
            bl=[(t,tuple(v) if t=='fig' else (tuple(map(lambda z: z,v)) if t=='nl' else v)) for t,v in r['blocos']]
            bl=[(t,(v[0],v[1]) if t=='tbl' and False else v) for t,v in bl]
            x=mathx.build(bl,figs);img={k:v[0] for k,v in figs.items()};man=True
        b=o['p']+'_'+COD[o['d']]
        out.setdefault(b,{})[i]={'x':x,'img':img,'m':False,'manual':man}
        o['b']=b
    except Exception as e: erros.append((i,repr(e)[:200]))
print('falta',len(falta),'erros',erros)
import os;os.makedirs('docx',exist_ok=True)
for b,v in out.items(): json.dump(v,open(f'docx/{b}.json','w'),separators=(',',':'))
json.dump(Q,open('antigas_txt.json','w'),ensure_ascii=False,separators=(',',':'))
print('pacotes',len(out),'questões',sum(len(v) for v in out.values()))
