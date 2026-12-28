"""Recorta as questões de uma prova UFU (PDF digital, coluna única) e lê o gabarito Tipo 1.
uso: python3 recorta.py <prova.pdf> <gabarito.pdf|-> <prefixo_id> <saida_dir>
Gera <saida>/<id>.jpg (imagem da questão, sem o rótulo QUESTÃO) e <saida>/<prefixo>.json com
[{i, q, d (disciplina do caderno), g, x (texto), paginas}]"""
import sys, os, re, json, io
import pymupdf as fitz
from PIL import Image, ImageOps

DISC = ['BIOLOGIA', 'FÍSICA', 'GEOGRAFIA', 'LÍNGUA PORTUGUESA', 'LITERATURA', 'SOCIOLOGIA', 'FILOSOFIA', 'HISTÓRIA',
        'MATEMÁTICA', 'QUÍMICA', 'INGLÊS', 'ESPANHOL', 'FRANCÊS', 'LÍNGUA ESTRANGEIRA', 'LÍNGUA INGLESA', 'LÍNGUA ESPANHOLA']
ZOOM = 2.2

def linhas(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if t:
                sz = max(s['size'] for s in l['spans'])
                out.append((l['bbox'], t, sz))
    return out

def analisa(doc):
    """marcos por página: questões (y0,y1,n), títulos de disciplina (y0,nome), topo útil, base útil"""
    P = []
    for pi, page in enumerate(doc):
        H = page.rect.height
        L = linhas(page)
        qs, ds, dy1 = [], [], {}
        top, bot = 0, H
        for (x0, y0, x1, y1), t, sz in L:
            tu = t.upper()
            if y0 < H * 0.12 and ('PROCESSO SELETIVO' in tu or re.fullmatch(r'TIPO\s*\d', tu)):
                top = max(top, y1 + 2)
            if y0 > H * 0.86 and (re.search(r'P[ÁA]GINA\s*\d+', tu) or (re.fullmatch(r'\d{1,2}', t) and y0 > H * 0.93) or
                                  (sz <= 10.5 and len(t) < 45 and re.sub(r'\s+', ' ', tu).strip().split(' - ')[0].split(':')[0].strip() in DISC + ['LÍNGUA ESTRANGEIRA'])):
                bot = min(bot, y0 - 2)
            ml = re.match(r'^L[ÍI]NGUA ESTRANGEIRA\s*[-–:]\s*(INGL[ÊE]S|ESPANHOL|FRANC[ÊE]S)', re.sub(r'\s+', ' ', tu)) if (sz >= 11 and y0 < H * 0.86) else None
            if ml: dy1[y0] = y1; ds.append((y0, {'INGLES': 'INGLÊS', 'FRANCES': 'FRANCÊS'}.get(ml.group(1).replace('Ê', 'E'), ml.group(1).replace('INGLES', 'INGLÊS'))) ); continue
            m = re.fullmatch(r'QUEST[ÃA]O\s*0?(\d{1,2})', re.sub(r'\s+', ' ', tu).strip())
            if m: qs.append((y0, y1, int(m.group(1))))
            elif re.sub(r'\s+', ' ', tu).strip() in DISC and sz >= 11 and y0 < H * 0.86: dy1[y0] = y1; ds.append((y0, re.sub(r'\s+', ' ', tu).strip()))
        # rodapé com nome da disciplina à esquerda ("Biologia      Página 3")
        P.append({'qs': sorted(qs), 'ds': sorted(ds), 'top': top, 'bot': bot, 'dy1': dy1})
    return P

def recorta(doc, P):
    """Cada questão = texto comum vigente (se houver) + trecho entre o rótulo QUESTÃO e o próximo marco.
    Texto comum: o que vem logo depois do título da seção, ou o que sobra depois da alternativa D) de uma questão
    (separado por um espaço vertical); vale para as questões seguintes da mesma seção até surgir outro."""
    res = []; st = {'disc': None, 'comum': [], 'novo': [], 'modo': 'c', 'atual': None}
    def tinta(pi, r):
        pix = doc[pi].get_pixmap(matrix=fitz.Matrix(0.6, 0.6), clip=r, colorspace=fitz.csGRAY)
        return sum(1 for v in pix.samples if v < 170)
    def add(pi, y0, y1):
        if y1 - y0 <= 8: return
        W = doc[pi].rect.width; r = fitz.Rect(0, y0, W, y1)
        tl = [l for l in linhas(doc[pi]) if l[0][1] >= y0 - 1 and l[0][3] <= y1 + 1 and l[1].strip()]
        if not tl and tinta(pi, r) < 300: return
        if st['modo'] == 'x': return
        if st['modo'] == 'q':
            L = sorted((l for l in linhas(doc[pi]) if l[0][1] >= y0 - 1 and l[0][3] <= y1 + 1), key=lambda l: l[0][1])
            dl = [l for l in L if re.match(r'^\(?D\)', l[1])]
            if dl:
                st['temD'] = True
                yd = dl[-1][0][1]; seg = [l for l in L if l[0][1] >= yd]
                fim = seg[0][0][3]; corte = None
                for l in seg[1:]:
                    if l[0][1] - fim > 14: corte = l[0][1]; break
                    fim = max(fim, l[0][3])
                if corte is not None and tinta(pi, fitz.Rect(0, corte - 2, W, y1)) >= 25:
                    st['atual'][2].append((pi, fitz.Rect(0, y0, W, corte - 2)))
                    st['novo'].append((pi, fitz.Rect(0, corte - 2, W, y1))); st['modo'] = 'c'; return
            st['atual'][2].append((pi, r))
        else:
            st['novo'].append((pi, r))
    for pi, info in enumerate(P):
        uteis = [l for l in linhas(doc[pi]) if info['top'] <= l[0][1] and l[0][3] <= info['bot'] + 1 and l[1].strip()
                 and not re.search(r'RASCUNHO|UNIVERSIDADE FEDERAL|PROGRAD|DIRPS|ingresso\.ufu|^\W*$', l[1], re.I)]
        if not uteis and not info['qs'] and not info['ds']:
            st.update(modo='x', atual=None, novo=[]); continue
        if st['modo'] == 'q' and st.get('temD'): st['modo'] = 'c'
        marcos = sorted([(y0, 'q', (y1, n)) for y0, y1, n in info['qs']] + [(y0, 'd', nm) for y0, nm in info['ds']], key=lambda z: z[0])
        y = info['top']
        for y0, tipo, dado in marcos:
            add(pi, y, y0 - 3)
            if tipo == 'd':
                st.update(disc=dado, comum=[], novo=[], modo='c', atual=None); y = info['dy1'].get(y0, y0 + 15) + 3; continue
            if st['novo']:
                tn = ' '.join(doc[pp].get_text(clip=rr) for pp, rr in st['novo'])
                if len(tn.split()) < 25 and res and res[-1][1] == st['disc']:
                    res[-1][2].extend(st['novo'])   # nota curta após a alternativa D (ex.: "Sugestão: use π = 3,1") pertence à questão anterior
                else:
                    st['comum'] = st['novo']
                st['novo'] = []
            y1, n = dado
            st['atual'] = [n, st['disc'], list(st['comum']), len(st['comum'])]; res.append(st['atual'])
            st['modo'] = 'q'; st['temD'] = False; y = y1 + 2
        add(pi, y, info['bot'])
    def txt(pt): return ' '.join(doc[pi].get_text(clip=r) for pi, r in pt)
    out = []
    for n, d, partes, nb in res:
        base, own = partes[:nb], partes[nb:]
        if base:
            tb, to = txt(base), txt(own)
            ls = re.search(r'quest[õo]es\s+(?:de\s+)?(?:n[úu]meros?\s+)?(\d{1,2}(?:\s*,\s*\d{1,2})+\s*e\s*\d{1,2}|\d{1,2}\s*(?:a|e|até)\s*\d{1,2})', tb, re.I)
            nn = [int(v) for v in re.findall(r'\d+', ls.group(1))] if ls else []
            rg = re.match(r'(\d+) (\d+)', '%d %d' % (min(nn), max(nn))) if nn else None
            if rg and not (int(rg.group(1)) <= n <= int(rg.group(2))): base = []
            elif re.search(r'(^|\n)\s*TEXTO\s+\d+\s*(\n|$)|(Leia|Considere)\s+o\s+(seguinte\s+)?texto|(Leia|Considere)\s+o\s+Texto\s+\d+\s+a\s+seguir', to, re.I): base = []
        base=[(a,b) for a,b in base if not (d=='FÍSICA' and re.search(r'cosθ|∆K',doc[a].get_text(clip=b)) and len(doc[a].get_text(clip=b).split())<700 and 'QUEST' not in doc[a].get_text(clip=b) and doc.page_count==42)]
        out.append((n, d, base + own))
    return out

def imagem(doc, partes):
    ims = []
    for pi, r in partes:
        pix = doc[pi].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=r)
        im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        # apaga avisos com a numeração original ("responda as questões 31 a 37")
        for (x0, y0, x1, y1), t, sz in linhas(doc[pi]):
            if y0 >= r.y0 - 1 and y1 <= r.y1 + 1 and re.search(r'respond\w*\s+(à|a)s?\s+quest(õ|o)es', t, re.I):
                im.paste((255, 255, 255), (0, int((y0 - r.y0) * ZOOM) - 2, im.width, int((y1 - r.y0) * ZOOM) + 3))
        g = im.convert('L'); W_, H_ = g.size; px = g.load()
        # remove filetes horizontais (linhas com >60% de pixels escuros) no pé e no topo do recorte
        def escura(yy): return sum(1 for xx in range(0, W_, 4) if px[xx, yy] < 225) > 0.5 * (W_ / 4)
        def vazia(yy): return all(px[xx, yy] > 225 for xx in range(0, W_))
        yb = H_ - 1
        while yb > 0:
            if vazia(yb) or escura(yb): yb -= 1
            else: break
        # marquinha solta no pé (resto de rodapé/quebra de página): bloco baixo e estreito, isolado por faixa branca
        while yb > 0:
            k = yb
            while k > 0 and not vazia(k): k -= 1
            cols = {xx for yy in range(k + 1, yb + 1) if not escura(yy) for xx in range(W_) if px[xx, yy] < 225}
            gap = 0
            while k - gap > 0 and vazia(k - gap): gap += 1
            if yb - k <= 14 and len(cols) <= 10 and gap >= 10:
                yb = k - gap
            else: break
        yt = 0
        while yt < yb:
            if vazia(yt): yt += 1
            else: break
        # marquinha solta no topo (mesmo critério)
        while yt < yb:
            k = yt
            while k < yb and not vazia(k): k += 1
            cols = {xx for yy in range(yt, k) if not escura(yy) for xx in range(W_) if px[xx, yy] < 225}
            gap = 0
            while k + gap < yb and vazia(k + gap): gap += 1
            if k - yt <= 14 and len(cols) <= 10 and gap >= 10:
                yt = k + gap
            else: break
        if yb - yt < 5: continue
        im = im.crop((0, yt, W_, yb + 1))
        inv = ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 25 else 0)
        bb = inv.getbbox()
        if not bb: continue
        ims.append(im.crop((0, bb[1], im.width, bb[3])))
    if not ims: return None
    # corta margens laterais comuns
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + 18 * (len(ims) - 1)
    out = Image.new('RGB', (W, H), 'white'); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + 18
    inv = ImageOps.invert(out.convert('L')).point(lambda v: 255 if v > 25 else 0); bb = inv.getbbox()
    out = out.crop((max(0, bb[0] - 30), 0, min(out.width, bb[2] + 30), out.height))
    out = tira_filetes(out)
    fin = Image.new('RGB', (out.width + 0, out.height + 40), 'white'); fin.paste(out, (0, 20))
    return fin

def tira_filetes(im):
    """apaga filetes horizontais soltos (separadores de página/rodapé da prova): linha fina (até 4 px) que cobre
    quase toda a largura, isolada por faixas brancas acima e abaixo e sem traços verticais nas pontas (não é tabela)"""
    g = im.convert('L'); W, H = g.size; px = g.load()
    def cob(y):
        xs = [x for x in range(0, W, 2) if px[x, y] < 245]
        return (len(xs) * 2 / W, xs[0] if xs else 0, xs[-1] if xs else 0)
    def branca(y): return sum(1 for x in range(0, W, 3) if px[x, y] <= 240) < W / 300
    y = 0
    while y < H:
        c, x0, x1 = cob(y)
        if c > 0.75:
            y2 = y
            while True:
                nx = [k for k in range(y2 + 1, min(H, y2 + 6)) if cob(k)[0] > 0.75]
                if not nx: break
                y2 = nx[-1] if all(cob(k)[0] > 0.75 or branca(k) for k in range(y2 + 1, nx[-1] + 1)) else y2
                if y2 < nx[-1]: break
            if y2 - y <= 12 and all(branca(k) for k in range(max(0, y - 8), y) if k >= 0) and all(branca(k) for k in range(y2 + 1, min(H, y2 + 9))):
                pontas = any(px[xx, yy] < 200 for xx in (x0, x0 + 1, x1, x1 - 1) for yy in (y - 5, y2 + 5) if 0 <= yy < H)
                if not pontas:
                    for k in range(y, y2 + 1):
                        for x in range(W): px[x, k] = 255
                    im = Image.merge('RGB', (g, g, g)) if False else im
                    for k in range(y, y2 + 1):
                        im.paste((255, 255, 255), (0, k, W, k + 1))
            y = y2 + 1
        else: y += 1
    return im

def gabarito(path):
    if path == '-': return {}
    t = fitz.open(path)
    txt = '\n'.join(p.get_text() for p in t)
    g = {}
    # linhas no formato "n L n L n L n L" (tipos 1..4): pega o primeiro par
    for ln in fitz.open(path)[0].get_text('text').split('\n'):
        pass
    toks = re.findall(r'(?<![\w])(\d{1,2})\s*\n?\s*([A-D]|N|\*|ANULADA)(?![\w])', txt)
    return toks, txt

if __name__ == '__main__':
    prova, gab, pref, saida = sys.argv[1:5]
    os.makedirs(saida, exist_ok=True)
    doc = fitz.open(prova); P = analisa(doc); R = recorta(doc, P)
    meta = []
    EN = set('the of and to is in that it for are was with as be by this which on from have not they or an their has'.split())
    ES = set('el la los las que de y en es por con una del se para su lo como más pero sus al le ya este también'.split())
    FR = set('le la les et des est une dans pour que qui pas sur au aux ce cette avec sont du'.split())
    def idioma(x):
        w = re.findall(r'[a-záéíóúñçàèùâêôœ]+', x.lower()); n = max(1, len(w))
        e = sum(t in EN for t in w) / n; s = sum(t in ES for t in w) / n; f = sum(t in FR for t in w) / n
        if e > .12 and e > s: return 'INGLÊS'
        if f > .10 and f > s and 'ñ' not in x: return 'FRANCÊS'
        if s > .12 and ('ñ' in x or ' el ' in x.lower() or ' los ' in x.lower()): return 'ESPANHOL'
        return None
    SUF = {'INGLÊS': '_ing', 'ESPANHOL': '_esp', 'FRANCÊS': '_fra'}
    # blocos: a numeração recomeça (n <= anterior) → novo bloco; blocos repetidos de números = línguas estrangeiras
    X = ['\n'.join(doc[pi].get_text('text', clip=r).strip() for pi, r in partes) for n, disc, partes in R]
    bloco = []; b = 0; prev = 0
    for k, (n, disc, partes) in enumerate(R):
        if n <= prev: b += 1
        bloco.append(b); prev = n
    nums = {}
    for k, (n, d, p_) in enumerate(R): nums.setdefault(n, set()).add(bloco[k])
    repet = {n for n, bs in nums.items() if len(bs) > 1}
    langb = {}
    for bb in set(bloco):
        ks = [k for k in range(len(R)) if bloco[k] == bb and R[k][0] in repet]
        if ks:
            w = re.findall(r'[a-záéíóúñçàèùâêôœ]+', '\n'.join(X[k] for k in ks).lower())
            e = sum(t in EN for t in w); sp = sum(t in ES for t in w) + 3 * sum('ñ' in t for t in w); f = sum(t in FR for t in w)
            langb[bb] = max([('INGLÊS', e), ('ESPANHOL', sp), ('FRANCÊS', f * 0.8)], key=lambda z: z[1])[0]
    for k, (n, disc, partes) in enumerate(R):
        x = X[k]
        if n in repet and bloco[k] in langb: disc = langb[bloco[k]]
        i = '%s_%02d%s' % (pref, n, SUF.get(disc, ''))
        im = imagem(doc, partes)
        if im is None: continue
        im.save(os.path.join(saida, i + '.jpg'), 'JPEG', quality=80, optimize=True)
        meta.append({'i': i, 'q': n, 'd': disc, 'x': x, 'pags': sorted({pi + 1 for pi, _ in partes}), 'h': im.height})
    json.dump(meta, open(os.path.join(saida, pref + '.json'), 'w'), ensure_ascii=False, indent=0)
    print(pref, len(meta), 'questões', [ (m['q'], m['d']) for m in meta][:3], '...', sorted({m['d'] for m in meta}, key=str))
