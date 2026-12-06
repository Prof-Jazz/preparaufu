"""Troca o texto-base por linhas numeradas (5, 10, 15...) com a quebra de linha da prova original (via OCR da coluna)."""
import json,re,sys,csv,collections,difflib
sys.path.insert(0,'/home/claude/fuv/work')
from aplica_lib import auto_parts, part_text
from xml.sax.saxutils import escape, unescape
def ocr_lines(pi,c,y0,y1):
    K=300/72;rows=list(csv.DictReader(open(f'/home/claude/fuv/ocr/c{pi:02d}_{c}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))
    L=collections.OrderedDict()
    for r in rows:
        t=(r.get('text') or '').strip()
        if not t or r['conf']=='-1': continue
        y=34+int(r['top'])/K
        if y0<=y<=y1: L.setdefault((r['block_num'],r['par_num'],r['line_num']),[]).append((int(r['left']),t))
    return [[t for _,t in sorted(v)] for v in L.values()]
RUN=re.compile(r'<w:r>(<w:rPr>.*?</w:rPr>)?((?:<w:t[^>]*>[^<]*</w:t>|<w:tab/>)*)</w:r>')
def words_of(pxml):
    out=[]  # lista de palavras; cada palavra = lista de (rpr,texto)
    cur=[]
    for m in RUN.finditer(pxml):
        rpr=m.group(1) or '';t=unescape(re.sub(r'</?w:t[^>]*>','',m.group(2)).replace('<w:tab/>',' '))
        for piece in re.split(r'(\s+)',t):
            if not piece: continue
            if piece.isspace():
                if cur: out.append(cur); cur=[]
            else: cur.append((rpr,piece))
    if cur: out.append(cur)
    return out
def norm(w): return re.sub(r'[^\wÀ-ÿ]','',w).lower()
def numera(x, i0, i1, linhas, recuo):
    parts=auto_parts(x); paras=[words_of(p) for p in parts[i0:i1+1]]
    W=[];starts=set()
    for P in paras: starts.add(len(W)); W+=P
    # alinha: cada linha do OCR começa na palavra cuja forma normalizada bate com a 1ª da linha
    pos=0; cuts=[]
    for k,L in enumerate(linhas):
        alvo=norm(''.join(L[:3])); best=None
        for j in range(pos, min(len(W), pos+25)):
            cand=norm(''.join(t for w in W[j:j+len(L[:3])] for _,t in w))
            if difflib.SequenceMatcher(None,cand,alvo).ratio()>0.85: best=j;break
        if best is None: raise ValueError(f'linha {k+1} não casou: {L[:4]}')
        cuts.append(best); pos=best+1
    assert cuts[0]==0
    cuts.append(len(W))
    ppr='<w:pPr><w:keepLines/><w:tabs><w:tab w:val="right" w:pos="340"/><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="0" w:line="252" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/></w:pPr>'
    out=''
    for k in range(len(linhas)):
        n=k+1; ws=W[cuts[k]:cuts[k+1]]
        num=f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">{n}</w:t></w:r>' if n%5==0 else ''
        body=''
        if recuo and cuts[k] in starts: body+='<w:r><w:t xml:space="preserve">    </w:t></w:r>'
        for wi,w in enumerate(ws):
            for si,(rpr,t) in enumerate(w):
                sp=' ' if (wi<len(ws)-1 and si==len(w)-1) else ''
                body+=f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)+sp}</w:t></w:r>'
        out+=f'<w:p>{ppr}<w:r><w:tab/></w:r>{num}<w:r><w:tab/></w:r>{body}</w:p>'
    pre=''.join(parts[:i0]); pos_=''.join(parts[i1+1:])
    return pre+out+'<w:p><w:pPr><w:spacing w:after="60"/></w:pPr></w:p>'+pos_
