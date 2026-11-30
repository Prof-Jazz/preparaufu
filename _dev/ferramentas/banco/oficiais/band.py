import sys,io,base64,json,re
import pymupdf as f
from PIL import Image
SEG=json.load(open('/home/claude/ufu/segs.json'))
_docs={}
def band(name, after, before, xfrac=None, dpi=300, xpad=0):
    """Recorta, na região da questão, a faixa entre a linha que contém `after` e a que contém `before`."""
    S=SEG[name];d=_docs.setdefault(S['file'],f.open(S['file']))
    for pn,top,bot in S['segs']:
        pg=d[pn];clip=f.Rect(S['X0'],top,S['X1'],bot)
        A=[r for r in pg.search_for(after,clip=clip)] if after else [f.Rect(0,top,0,top)]
        Bs=[r for r in pg.search_for(before,clip=clip)] if before else [f.Rect(0,bot,0,bot)]
        if not A or not Bs: continue
        y0=max(a.y1 for a in A if a.y0<A[0].y1+16)+1; y1=min(b.y0 for b in Bs if b.y0>y0)-1
        x1=S['X1']+xpad if not xfrac else S['X0']+(S['X1']-S['X0'])*xfrac
        r=f.Rect(S['X0']-xpad,y0,x1,y1)
        pm=pg.get_pixmap(clip=r,dpi=dpi);im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
        bb=im.convert('L').point(lambda v:255 if v<240 else 0).getbbox()
        im=im.crop((max(0,bb[0]-8),max(0,bb[1]-8),min(im.width,bb[2]+8),min(im.height,bb[3]+8)))
        b=io.BytesIO();im.save(b,'PNG',optimize=True)
        im.save(f'/home/claude/lote/{name}_band.png')
        return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode(), im.size
    raise ValueError('âncoras não encontradas '+name)

def _trim(im, thr=235, pad=6):
    bb=im.convert('L').point(lambda v:255 if v<thr else 0).getbbox()
    return im.crop((max(0,bb[0]-pad),max(0,bb[1]-pad),min(im.width,bb[2]+pad),min(im.height,bb[3]+pad)))

def _out(name,L,im):
    b=io.BytesIO();im.save(b,'PNG',optimize=True);im.save(f'/home/claude/lote/{name}_{L}.png')
    return ('data:image/png;base64,'+base64.b64encode(b.getvalue()).decode(), im.size)

def alt_bands(name, after, mode='side', dpi=300, letters='ABCD', xl=None):
    """Recorta cada alternativa-imagem separadamente, apagando as letras.
    side: letras à esquerda das imagens (empilhadas); top: letra no canto superior esquerdo (grade)."""
    S=SEG[name];d=_docs.setdefault(S['file'],f.open(S['file']))
    labs={};started=after is None;ay0={}
    for pn,top,bot in S['segs']:
        pg=d[pn];clip=f.Rect(0,top,pg.rect.width,bot);ay=top
        if not started:
            A=pg.search_for(after,clip=clip)
            if not A: continue
            ay=max(a.y1 for a in A if a.y0<A[0].y1+16);started=True
        ay0[pn]=(ay,bot)
        for L in letters:
            if L in labs: continue
            R=[r for r in pg.search_for(L+')',clip=clip) if r.y0>=ay-1]
            if R: labs[L]=(pn,R[0])
    assert len(labs)==len(letters),('labels',name,list(labs))
    k=dpi/72;out={}
    pages=sorted({v[0] for v in labs.values()})
    for pn in pages:
        pg=d[pn];ay,bot=ay0[pn];LL={L:r for L,(p,r) in labs.items() if p==pn}
        X0=min(r.x0 for r in LL.values())-(xl if xl is not None else 0); X1=S['X1']+30
        pm=pg.get_pixmap(clip=f.Rect(X0,ay+1,X1,bot),dpi=dpi);im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
        from PIL import ImageDraw
        dr=ImageDraw.Draw(im)
        for r in LL.values(): dr.rectangle([(r.x0-X0)*k-2,(r.y0-ay-1)*k-2,(r.x1-X0)*k+2,(r.y1-ay-1)*k+2],fill='white')
        if mode=='top':
            for L,r in LL.items():
                same=sorted([q for q in LL.values() if abs(q.x0-r.x0)<40],key=lambda q:q.y0)
                nxt=[q for q in same if q.y0>r.y0+5]; right=[q for q in LL.values() if q.x0>r.x0+40]
                y1=(nxt[0].y0-ay-1)*k-4 if nxt else im.height
                x1=(min(q.x0 for q in right)-X0)*k-4 if right else im.width
                x0=(r.x0-(xl or 0)-X0)*k
                out[L]=_out(name,L,_trim(im.crop((int(x0),int((r.y0-ay-1)*k-4),int(x1),int(y1)))))
        else:
            g=im.convert('L');W,H=g.size;px=g.load()
            ink=[any(px[x,y]<200 for x in range(0,W,2)) for y in range(H)]
            runs=[];y=0
            while y<H:
                if ink[y]:
                    y0=y
                    while y<H and ink[y]: y+=1
                    runs.append([y0,y])
                y+=1
            cents={L:((r.y0+r.y1)/2-ay-1)*k for L,r in LL.items()}
            grp={L:[] for L in LL}
            for a,b in runs:
                c=(a+b)/2;L=min(cents,key=lambda q:abs(cents[q]-c));grp[L].append((a,b))
            for L,rs in grp.items():
                a=min(x for x,_ in rs);b=max(y for _,y in rs)
                out[L]=_out(name,L,_trim(im.crop((0,a,W,b))))
    return out

def imgblock(name, idx=0, dpi=220, pad=2, below=0):
    """Renderiza o idx-ésimo bloco de imagem (foto) da questão, com 'below' pt extras abaixo (legenda)."""
    S=SEG[name];d=_docs.setdefault(S['file'],f.open(S['file']));bl=[]
    for pn,top,bot in S['segs']:
        pg=d[pn]
        for b in pg.get_text('dict',clip=f.Rect(S['X0']-10,top,S['X1']+10,bot))['blocks']:
            if b['type']==1:
                r_=f.Rect(b['bbox']); r_.normalize()
                if r_.height>2 and r_.width>2: bl.append((pn,r_))
    if idx==-1:
        pn=bl[0][0];r=f.Rect(bl[0][1])
        for p_,q in bl:
            if p_==pn: r|=q
    else: pn,r=bl[idx]
    pg=d[pn]
    r=f.Rect(r.x0-pad,r.y0-pad,r.x1+pad,r.y1+pad+below)
    pm=pg.get_pixmap(clip=r,dpi=dpi);im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
    b=io.BytesIO();im.save(b,'JPEG',quality=88);im.save(f'/home/claude/lote/{name}_img{idx}.jpg')
    return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode(), im.size
