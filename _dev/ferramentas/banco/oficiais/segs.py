import pymupdf as f,re,unicodedata,json,glob,sys
import numpy as np
from PIL import Image
exec(open('/home/claude/ufu/crop.py').read().split("items=json.load")[0])
items=json.load(open('/home/claude/ufu/items.json'))
DPI=100;S=DPI/72
def N(s): return unicodedata.normalize('NFC',s).replace('Ã O','ÃO').strip()
def run(prova):
    fn=glob.glob(f'/mnt/user-data/uploads/{P[prova]}-*')[0];d=f.open(fn)
    heads=[];hdrs={};bands={};stop={};xs=[];disc=None
    for pi,p in enumerate(d):
        H=p.rect.height;J=[];hdrs[pi]=[]
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                t=N(''.join(s['text'] for s in l['spans']));r=f.Rect(l['bbox'])
                if not t: continue
                m=QH.match(re.sub(r'\s+',' ',t))
                if m: heads.append([pi,r.y0,int(m.group(1)),disc,r.y1]);continue
                if HDR.match(t): disc=HDR.match(t).group(1);hdrs[pi].append(r.y0);continue
                if JUNK.search(t) and (r.y0<H*0.12 or r.y0>H*0.82) and (not re.fullmatch(r'\d{1,2}',t) or r.y0>H*0.93 or r.y1<H*0.07): J.append(r);continue
                if H*0.12<r.y0<H*0.82: xs.append((r.x0,r.x1))
        foot=[r.y0 for r in J if r.y0>H*0.8];head=[r.y1 for r in J if r.y1<H*0.15]
        bands[pi]=(max(head)+3 if head else 36, min(foot)-4 if foot else H-40)
        stop[pi]=bool(re.search(r'REDAÇÃO|RASCUNHO|FOLHA DE RESPOSTA',p.get_text()))
    X0=np.percentile([a for a,b in xs],1)-6;X1=np.percentile([b for a,b in xs],99)+6
    heads=[h for h in heads if h[3]!='FRANCÊS']
    its=[i for i in items if i['prova']==prova]
    assert len(heads)==len(its),(prova,len(heads),len(its))
    for h,i in zip(heads,its): assert h[2]==int(i['q'])
    # also need french heads positions to bound regions: recompute all heads incl. french
    allh=[];shared=[]
    for pi,p in enumerate(d):
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                t=N(''.join(s['text'] for s in l['spans']))
                if QH.match(re.sub(r'\s+',' ',t)): allh.append((pi,l['bbox'][1]))
                m2=re.search(r'quest(?:ões|oes) (\d{1,2}) e (\d{1,2})',t)
                if m2 and re.search(r'referência|responder|Leia',t): allh.append((pi,l['bbox'][1]-2));shared.append((pi,l['bbox'][1]-2,int(m2.group(1)),int(m2.group(2))))
    allh.sort()
    cache={}
    def page(pi):
        if pi not in cache:
            pm=d[pi].get_pixmap(dpi=DPI);cache.clear();cache[pi]=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
        return cache[pi]
    out=[]
    for k,(pi,y,q,dd,y1h) in enumerate(heads):
        nxt=[h for h in allh if h>(pi,y+1)]
        end=nxt[0] if nxt else (min(pi+1,len(d)-1),1e9)
        segs=[]
        for pj in range(pi,end[0]+1):
            if pj>pi+2: break
            if pj!=pi and stop[pj]: break
            if not nxt and pj!=pi: break
            if pj!=pi and not any(hy<l['bbox'][1]<fy for b in d[pj].get_text('dict')['blocks'] for l in b.get('lines',[]) if ''.join(s['text'] for s in l['spans']).strip()): break
            hy,fy=bands[pj]
            top=y1h+1 if pj==pi else hy
            bot=min(fy,end[1]-4) if pj==end[0] else fy
            hh=[v for v in hdrs[pj] if v>top+5 and v<bot]
            if hh: bot=min(hh)-3
            if bot-top<8: continue
            segs.append((pj,top,bot))
            if hh: break
        for sp,sy,qa,qb in shared:
            if q in (qa,qb) and abs(sp-pi)<=1:
                hn=[h for h in allh if h>(sp,sy+1)][0]
                segs=[(sp,sy,hn[1]-4)]+segs if hn[0]==sp else segs
        dsc=its[k]['disc'];name=f"{prova}_{q:02d}"+({'ESPANHOL':'_esp','INGLÊS':'_ing'}.get(dsc,''))
        SEG[name]=dict(file=fn,X0=float(X0),X1=float(X1),segs=[(int(p),float(t),float(b)) for p,t,b in segs])

    return out
SEG={}
res=[]
for pv in (sys.argv[1].split(',') if sys.argv[1]!='all' else P):
    try: run(pv)
    except AssertionError as e: print('ERRO',e)
json.dump(SEG,open('/home/claude/ufu/segs.json','w'));print(len(SEG))
