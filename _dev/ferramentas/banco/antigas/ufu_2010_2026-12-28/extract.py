"""Converte cada questão do banco em um fragmento WordprocessingML editável.
Saída: /home/claude/docxq/<bundle>.json  ->  {id: {"x": wml, "img": {key: dataURI}, "m": bool}}
"""
import pymupdf as f, json, re, unicodedata, io, base64, sys, os, collections
from xml.sax.saxutils import escape
from PIL import Image

UNCOV = []
SIDEBY = []
SEG = json.load(open('/home/claude/ufu/segs.json'))
BANK = {o['i']: o for o in json.load(open('/home/claude/banco/pub/banco.json'))}
OUT = '/home/claude/docxq'; os.makedirs(OUT, exist_ok=True)
MATHFONT = re.compile(r'Math|Symbol|MT ?Extra|Euclid|Cambria|STIX|Mathematica|LMRoman|CMMI|CMSY|CMR', re.I)
MATHCH = re.compile('[\U0001D400-\U0001D7FF√∑∫∞≤≥≠∓∝∂∇⋅⇒⇔∈∉⊂⊃∪∩∀∃]')
ALT = re.compile(r'^([A-D])\)\s*')
ROM = re.compile(r'^(VI|IV|V|III|II|I|vi|iv|v|iii|ii|i)\s*[\.\)-]\s+|^(VI|IV|V|III|II|I|vi|iv|v|iii|ii|i)\s*[\.\)]$')
NUMI = re.compile(r'^\(?(\d{1,2})\)\s+')
CAPRE = re.compile(r'^(Figura|Fonte|Disponível|Gráfico|Tabela|Imagem|Foto)', re.I)
N = lambda s: unicodedata.normalize('NFC', s)

def runs_xml(runs):
    x = []
    for t, b, i, va in runs:
        if not t: continue
        rp = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>' + ('<w:b/>' if b else '') + ('<w:i/>' if i else '') + (f'<w:vertAlign w:val="{va}"/>' if va else '')
        x.append(f'<w:r><w:rPr>{rp}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
    return ''.join(x)

def para(kind, runs, keep=True, size=21):
    keepx = '<w:keepNext/><w:keepLines/>' if keep else '<w:keepLines/>'
    if kind == 'alt':
        ppr = f'{keepx}<w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="90"/><w:ind w:left="397" w:hanging="397"/>'
    elif kind == 'item':
        ppr = f'{keepx}<w:tabs><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="80"/><w:ind w:left="567" w:hanging="454"/><w:jc w:val="both"/>'
    elif kind == 'ref':
        ppr = f'{keepx}<w:spacing w:before="40" w:after="140"/><w:jc w:val="right"/>'
    elif kind == 'cap':
        ppr = f'{keepx}<w:spacing w:after="120"/><w:jc w:val="center"/>'
    elif kind == 'img':
        ppr = f'{keepx}<w:spacing w:before="60" w:after="40"/><w:jc w:val="center"/>'
    elif kind == 'q':
        ppr = f'{keepx}<w:spacing w:after="60"/><w:ind w:left="1134"/><w:jc w:val="both"/>'
    elif kind == 'v':
        ppr = f'{keepx}<w:spacing w:after="0"/><w:ind w:left="567"/>'
    elif kind == 'pi':
        ppr = f'{keepx}<w:spacing w:after="100"/><w:ind w:firstLine="567"/><w:jc w:val="both"/>'
    else:
        ppr = f'{keepx}<w:spacing w:after="100"/><w:jc w:val="both"/>'
    rpr = f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    body = runs if isinstance(runs, str) else runs_xml(runs)
    body = body.replace('</w:rPr><w:t', rpr + '</w:rPr><w:t')
    return f'<w:p><w:pPr>{ppr}</w:pPr>{body}</w:p>'

def merge_rects(rs, gap=10):
    rs = [f.Rect(r) for r in rs]
    changed = True
    while changed:
        changed = False
        out = []
        for r in rs:
            for j, o in enumerate(out):
                if (r.x0 - gap < o.x1 and o.x0 - gap < r.x1 and r.y0 - gap < o.y1 and o.y0 - gap < r.y1):
                    out[j] = f.Rect(min(o.x0, r.x0), min(o.y0, r.y0), max(o.x1, r.x1), max(o.y1, r.y1)); changed = True; break
            else:
                out.append(f.Rect(r))
        rs = out
    return rs

def render(page, rect, dpi, photo, white=()):
    pm = page.get_pixmap(clip=rect, dpi=dpi)
    im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    if white:
        from PIL import ImageDraw
        dr = ImageDraw.Draw(im); k = dpi / 72
        for w in white:
            dr.rectangle([(w.x0 - rect.x0) * k - 1, (w.y0 - rect.y0) * k - 1, (w.x1 - rect.x0) * k + 1, (w.y1 - rect.y0) * k + 1], fill='white')
    b = io.BytesIO()
    if photo: im.save(b, 'JPEG', quality=85); mt = 'image/jpeg'
    else: im.save(b, 'PNG', optimize=True); mt = 'image/png'
    return 'data:%s;base64,%s' % (mt, base64.b64encode(b.getvalue()).decode()), im.size

def img_para(key, wpt, hpt):
    return para('img', f'{{{{IMG:{key}:{int(wpt*12700)}:{int(hpt*12700)}}}}}')

def convert(name, docs, bandmode=False):
    S = SEG[name]; d = docs.setdefault(S['file'], f.open(S['file']))
    X0, X1 = S['X0'], S['X1']; TW = 481.9  # largura útil em pt (17 cm)
    lines, figs, ismath, imgs = [], [], False, {}
    SIDE = []
    for si, (pn, top, bot) in enumerate(S['segs']):
        pg = d[pn]
        clip = f.Rect(X0 - 12, top, X1 + 30, bot)
        D = pg.get_text('dict', clip=clip)
        boxes = [f.Rect(min(b['bbox'][0], b['bbox'][2]), min(b['bbox'][1], b['bbox'][3]), max(b['bbox'][0], b['bbox'][2]), max(b['bbox'][1], b['bbox'][3])) & clip for b in D['blocks'] if b['type'] == 1]
        boxes = [b_ for b_ in boxes if not b_.is_empty]
        photo = bool(boxes)
        draws = []
        for dr in pg.get_drawings():
            r = dr['rect']
            if not r.intersects(clip): continue
            fl = dr.get('fill'); co = dr.get('color')
            if fl and all(v > 0.97 for v in fl) and (co is None or all(v > 0.97 for v in co)): continue  # fundo branco
            if r.height < 1.5 and r.width > (X1 - X0) * 0.8: continue  # filete separador
            r2 = r & clip
            if r2.is_empty or (r2.height < 0.5 and r2.width < 0.5): continue
            draws.append(r2)
        cl = merge_rects(boxes + draws, 12)
        tl = []
        for b in D['blocks']:
            if b['type'] != 0: continue
            for l in b['lines']:
                sp = [s for s in l['spans'] if s['text'].strip() or s['text'] == ' ']
                if not ''.join(s['text'] for s in sp).strip(): continue
                tl.append((f.Rect(l['bbox']), sp))
        # cluster = figura se tiver imagem ou desenho não-trivial; texto dentro vira parte da figura
        figrects = []
        for c in cl:
            inside = [t for t in tl if f.Rect(t[0]).intersects(c) and (t[0] & c).get_area() > 0.5 * t[0].get_area()]
            ndraw = sum(1 for r in draws if c.contains(r))
            nimg = sum(1 for r in boxes if c.intersects(r))
            if not nimg and ndraw <= 2 and len(inside) >= 2 and c.width > (X1 - X0) * 0.6:
                continue  # moldura em volta de texto: mantém como texto
            if c.width < 6 or c.height < 6: continue  # filetes e sublinhados soltos
            figrects.append(c)
        figrects = merge_rects(figrects, 6)
        # rótulos curtos colados à figura (títulos, eixos) passam a fazer parte dela
        NOABS2 = re.compile(r'^([A-D]\)|(VI|IV|V|III|II|I|i{1,3}|iv|vi?)[.)]\s|Disponível|Disponivel|Fonte:|https?://)')
        grow = True
        while grow and figrects:
            grow = False
            for t in tl:
                r = t[0]; tx = ''.join(s['text'] for s in t[1]).strip()
                if len(tx) > 30 or NOABS2.match(tx) or (len(tx) > 12 and tx[-1:] in '.:;?'): continue
                for j, c in enumerate(figrects):
                    if c.contains(r): break
                    if f.Rect(c.x0 - 14, c.y0 - 14, c.x1 + 14, c.y1 + 14).intersects(r) and (r & c).get_area() <= 0.5 * r.get_area():
                        figrects[j] = c | r; grow = True; break
            figrects = merge_rects(figrects, 6)
        if bandmode and figrects:
            NOABS = re.compile(r'^([A-D]\)|(VI|IV|V|III|II|I|i{1,3}|iv|vi?)[.)]\s|Disponível|Disponivel|Fonte:|https?://)')
            bands = [[c.y0, c.y1] for c in figrects]
            def ttxt(t): return ''.join(s['text'] for s in t[1]).strip()
            changed = True
            while changed:
                changed = False
                bands.sort(); mb = []
                for b in bands:
                    if mb and b[0] <= mb[-1][1] + 2: mb[-1][1] = max(mb[-1][1], b[1])
                    else: mb.append(list(b))
                bands = mb
                for t in tl:
                    r = t[0]; tx = ttxt(t)
                    for b in bands:
                        ov = min(r.y1, b[1]) - max(r.y0, b[0])
                        inside = ov > 0.5 * r.height
                        near = (b[0] - 14 < r.y1 <= b[0] + 1 or b[1] - 1 <= r.y0 < b[1] + 14)
                        if (inside or (near and len(tx) <= 30 and not NOABS.match(tx))) and not (r.y0 >= b[0] - 0.5 and r.y1 <= b[1] + 0.5):
                            if NOABS.match(tx) and not inside: continue
                            b[0] = min(b[0], r.y0); b[1] = max(b[1], r.y1); changed = True
            figrects = []
            for b in bands:
                xs = [c for c in merge_rects(boxes + draws, 12) if c.y1 > b[0] and c.y0 < b[1]]
                xs += [t[0] for t in tl if t[0].y0 >= b[0] - 0.5 and t[0].y1 <= b[1] + 0.5]
                x0 = min(r.x0 for r in xs); x1 = max(r.x1 for r in xs)
                figrects.append(f.Rect(x0, b[0], x1, b[1]))
        # legendas sob figuras estreitas (contidas na largura da figura) entram na figura
        grow = True
        while grow and figrects:
            grow = False
            for t in tl:
                r = t[0]; tx = ''.join(s_['text'] for s_ in t[1]).strip()
                if re.match(r'^([A-D]\)|Disponível|Disponivel|Fonte:|https?://)', tx): continue
                for j, c in enumerate(figrects):
                    if c.contains(r) or c.width > (X1 - X0) * 0.75: continue
                    if r.x0 >= c.x0 - 6 and r.x1 <= c.x1 + 6 and c.y1 - 2 <= r.y0 <= c.y1 + 10:
                        figrects[j] = c | r; grow = True; break
        sidefigs = [f.Rect(c) for c in figrects if c.width < (X1 - X0) * 0.75]
        for r_ in boxes + [d_ for d_ in draws if d_.width > 8 and d_.height > 8]:
            if not any(f.Rect(c.x0 - 4, c.y0 - 4, c.x1 + 4, c.y1 + 4).contains(r_) for c in figrects):
                if any(r_.intersects(t[0]) and (t[0] & r_).get_area() > 0.3 * t[0].get_area() for t in tl): continue
                if any(r_.intersects(c) for c in figrects) or r_ in boxes:
                    UNCOV.append((name, si, [round(v) for v in r_]))
        merged = True
        while merged:
            merged = False
            for i_, a_ in enumerate(figrects):
                for j_, b_ in enumerate(figrects[i_+1:], i_+1):
                    if min(a_.y1, b_.y1) - max(a_.y0, b_.y0) > 10:
                        SIDEBY.append(name); figrects[i_] = a_ | b_; del figrects[j_]; merged = True; break
                if merged: break
        for c in figrects:
            c2 = f.Rect(c.x0 - 3, c.y0 - 3, c.x1 + 3, c.y1 + 3) & f.Rect(X0 - 20, top, X1 + 30, bot)
            key = f'f{len(imgs)+1}'
            kept = [t[0] for t in tl if t[0].intersects(c2) and not ((t[0] & c).get_area() > 0.5 * t[0].get_area()) and not (bandmode and t[0].y0 >= c.y0 - 0.5 and t[0].y1 <= c.y1 + 0.5)]
            uri, _ = render(pg, c2, 300 if not photo else 220, any(c.intersects(bx) for bx in boxes), kept)
            imgs[key] = uri
            w = min(c2.width, TW); h = c2.height * w / c2.width
            side = [t[0] for t in tl if t[0].y0 < c.y1 - 2 and t[0].y1 > c.y0 + 2 and (t[0].x0 > c.x1 or t[0].x1 < c.x0) and not t[0].intersects(c)]
            fy = min([c2.y0] + [r_.y0 - 0.5 for r_ in side])
            figs.append((si, fy, key, w, h))
            SIDE.append((si, c, side))
        for r, sp in tl:
            if any((r & c).get_area() > 0.5 * r.get_area() for c in figrects if r.intersects(c)): continue
            if bandmode and any(r.y0 >= c.y0 - 0.5 and r.y1 <= c.y1 + 0.5 for c in figrects): continue
            for s in sp:
                if MATHFONT.search(s['font']) or MATHCH.search(s['text']): ismath = True
            lines.append((si, r, sp))
    HDR = re.compile(r'^\s*(?:LÍNGUA ESTRANGEIRA ?[-:–]? ?)?(BIOLOGIA|FILOSOFIA|FÍSICA|GEOGRAFIA|HISTÓRIA|ESPANHOL|INGLÊS|FRANCÊS|LÍNGUA PORTUGUESA|LITERATURA|MATEMÁTICA|QUÍMICA|SOCIOLOGIA|REDAÇÃO)\s*$')
    lines = [l for l in lines if not HDR.match(N(''.join(s['text'] for s in l[2])))]
    if lines:
        xs0 = sorted(l[1].x0 for l in lines); xs1 = sorted(l[1].x1 for l in lines)
        ml, mr_ = xs0[len(xs0) // 4], xs1[3 * len(xs1) // 4]
        def isnum(l):
            t = ''.join(s['text'] for s in l[2]).strip()
            return re.fullmatch(r'\d{1,3}', t) and (l[1].x1 < ml + 2 or l[1].x0 > mr_ - 6)
        lines = [l for l in lines if not isnum(l)]
    # ordenar e unir linhas na mesma altura
    lines.sort(key=lambda t: (t[0], round(t[1].y0 / 3), t[1].x0))
    rows = []
    for si, r, sp in lines:
        if rows and rows[-1][0] == si and abs(rows[-1][1].y0 - r.y0) < 3 and abs(rows[-1][1].y1 - r.y1) < 4:
            rows[-1][1] |= r; rows[-1][2].extend([None] + sp)
        else:
            rows.append([si, f.Rect(r), list(sp)])
    # marcadores I., II., ... soltos: juntar à linha de texto correspondente
    RM = re.compile(r'^(VI|IV|V|III|II|I|vi|iv|v|iii|ii|i)\s*[\.\)]$')
    k = 0
    while k < len(rows):
        t = ''.join(s['text'] for s in rows[k][2] if s).strip()
        if RM.match(t):
            cands = [j for j in range(len(rows)) if j != k and rows[j][0] == rows[k][0] and not RM.match(''.join(s['text'] for s in rows[j][2] if s).strip())
                     and rows[j][1].x0 > rows[k][1].x1 - 2 and abs(rows[j][1].y0 - rows[k][1].y0) < 8]
            if cands:
                j = min(cands, key=lambda j: abs(rows[j][1].y0 - rows[k][1].y0))
                rows[j][2] = list(rows[k][2]) + [None] + rows[j][2]; rows[j][1] |= rows[k][1]
                del rows[k]; continue
        k += 1
    if not rows: return None, imgs, ismath
    sizes = collections.Counter(round(s['size']) for _, _, sp in rows for s in sp if s)
    body = sizes.most_common(1)[0][0]
    left = min(r.x0 for _, r, _ in rows)
    right = max(r.x1 for _, r, _ in rows)
    def mkruns(sp):
        out = []
        base = max((s['size'] for s in sp if s), default=body)
        for s in sp:
            if s is None: out.append(['\t', False, False, None]); continue
            t = N(s['text'])
            b = bool(s['flags'] & 16) or bool(re.search(r'Bold|Black|Heavy', s['font']))
            i = bool(s['flags'] & 2) or bool(re.search(r'Italic|Oblique', s['font']))
            va = None
            if s['size'] < base * 0.8:
                bl = [q for q in sp if q and q['size'] >= base * 0.9]
                q0 = min(bl, key=lambda q: abs((q['bbox'][0] + q['bbox'][2]) / 2 - (s['bbox'][0] + s['bbox'][2]) / 2)) if bl else None
                dy = s['origin'][1] - q0['origin'][1] if q0 else 0
                va = 'subscript' if dy > 0.7 else 'superscript' if (dy < -1.2 or s['flags'] & 1) else None
            if out and out[-1][1:] == [b, i, va]: out[-1][0] += t
            else: out.append([t, b, i, va])
        return out
    _g = sorted(rows[i][1].y0 - rows[i-1][1].y1 for i in range(1, len(rows)) if rows[i][0] == rows[i-1][0] and 0 < rows[i][1].y0 - rows[i-1][1].y1 < 40)
    MEDGAP = _g[len(_g) // 2] if _g else 0
    paras = []  # [kind, runs, si, y]
    prev = None
    locR = []
    for k_, (si_, r_, _) in enumerate(rows):
        nb = [rr.x1 for (s2, rr, _) in rows[max(0, k_ - 4):k_ + 5] if s2 == si_]
        mu = sum(nb) / len(nb); sd = (sum((v - mu) ** 2 for v in nb) / len(nb)) ** .5
        effR = None
        for (s3, c3, side3) in SIDE:
            if s3 == si_ and r_.y0 < c3.y1 - 2 and r_.y1 > c3.y0 + 2:
                effR = c3.x0 - 4 if r_.x1 <= c3.x0 + 2 else right
        if effR is not None: locR.append((effR, False))
        else: locR.append((max(nb), sd > 22 and max(nb) < right - 40))
    for k_, (si, r, sp) in enumerate(rows):
        txt = ''.join(s['text'] for s in sp if s).strip()
        dash = re.match(r'^(VI|IV|V|III|II|I)\s*[-–]\s*(?=[A-ZÀ-Ú“"\d])', txt)
        small = max((s['size'] for s in sp if s and s['text'].strip()), default=body) < body - 0.6
        kind = None
        if ALT.match(txt): kind = 'alt'
        elif dash: kind = 'item'
        elif ROM.match(txt) or (sp[0] and re.fullmatch(r'(VI|IV|V|III|II|I|vi|iv|v|iii|ii|i)\.', sp[0]['text'].strip()) and None in sp): kind = 'item'
        elif small and r.x1 > right - 8 and r.x0 > left + 60: kind = 'ref'
        elif re.match(r'^(Disponível em|Disponivel em|https?://|Fonte:|Adaptado de)', txt): kind = 'ref'
        elif small and abs((r.x0 + r.x1) / 2 - (left + right) / 2) < 25 and (CAPRE.match(txt) or r.width < (right - left) * 0.7): kind = 'cap'
        runs = mkruns(sp)
        cont = False
        if prev and kind is None and prev[0] in ('p', 'pi', 'ref') and prev[2] == si:
            isref = prev[0] == 'ref'
            gap = r.y0 - prev[4].y1
            lh = r.height
            ended = (prev[4].x1 < locR[k_ - 1][0] - 35 or locR[k_ - 1][1]) and prev[0] != 'ref'
            indented = r.x0 > prev[4].x0 + 12 and prev[0] in ('p', 'pi')
            boldstart = bool(sp[0] and (sp[0]['flags'] & 16 or re.search(r'Bold|Black', sp[0]['font']))) and txt[:1].isupper()
            prevend = ''.join(x[0] for x in prev[1]).rstrip()[-1:] in '.:?!'
            if gap < max(lh * 0.75, MEDGAP + lh * 0.45) and not ended and not indented and not isref and not (boldstart and prevend): cont = True
            if prev[0] == 'ref' and gap < lh and small: cont = True
            if prev[0] in ('alt', 'item') and gap < lh * 0.9 and r.x0 > left + 8 and not (prevend and txt[:1].isupper()): cont = True
        pend_ = prev and ''.join(x[0] for x in prev[1]).rstrip()[-1:] in '.?!'
        if prev and kind is None and prev[0] in ('alt', 'item') and prev[2] == si and r.y0 - prev[4].y1 < r.height * 0.9 and r.x0 > left + 8 and not (pend_ and txt[:1].isupper()): cont = True
        if prev and kind == 'ref' and prev[0] == 'ref' and prev[2] == si and r.y0 - prev[4].y1 < r.height * 0.9: cont = True
        if cont:
            last = prev[1]
            if last and runs:
                end = last[-1][0]
                if not end.endswith('-') and not end.endswith(' '): last[-1][0] = end + ' '
            prev[1].extend(runs); prev[4] = prev[4] | r; continue
        if kind is None: kind = 'pi' if r.x0 > left + 12 else 'p'
        prev = [kind, runs, si, r.y0, f.Rect(r)]
        paras.append(prev)
    alts = [p for p in paras if p[0] == 'alt']
    if alts and any((g[0], g[1]) > (alts[0][2], alts[0][3] - 4) for g in figs):
        return None, imgs, True
    if len(alts) not in (0, 4): ismath = True  # alternativas não reconhecidas: usa imagem
    # montar XML intercalando figuras pela posição
    items = [(p[2], p[3], 'p', p) for p in paras] + [(g[0], g[1], 'f', g) for g in figs]
    items.sort(key=lambda t: (t[0], t[1]))
    xs = []
    for k, (_, _, typ, it) in enumerate(items):
        lastone = k == len(items) - 1
        if typ == 'f':
            xs.append(img_para(it[2], it[3], it[4]).replace('<w:keepNext/>', '' if lastone else '<w:keepNext/>')); continue
        kind, runs = it[0], it[1]
        for rr in runs: rr[0] = re.sub(r'\s+', ' ', rr[0]) if rr[0] != '\t' else rr[0]
        while runs and not runs[0][0].strip(): runs.pop(0)
        if not runs: continue
        runs[0][0] = runs[0][0].lstrip()
        if kind == 'alt':
            m = ALT.match(runs[0][0]); letter = m.group(1)
            runs[0][0] = runs[0][0][m.end():]
            runs = [[f'{letter})', False, False, None], ['\t', False, False, None]] + [x for x in runs if x[0] != '\t' or True]
            runs = [x for j, x in enumerate(runs) if not (j > 1 and x[0] == '\t')]
            if len(runs) > 2: runs[2][0] = runs[2][0].lstrip()
        elif kind == 'item':
            md = re.match(r'^(VI|IV|V|III|II|I)\s*[-–]\s*', ''.join(x[0] for x in runs).replace('\t', ''))
            if md:
                runs = [x for x in runs if x[0] != '\t']; n_ = md.end()
                while n_ > 0:
                    if len(runs[0][0]) <= n_: n_ -= len(runs[0][0]); runs.pop(0)
                    else: runs[0][0] = runs[0][0][n_:]; n_ = 0
                runs = [[md.group(1) + ' -', False, False, None], ['\t', False, False, None]] + runs
            elif runs[0][0].strip() in ('I.', 'II.', 'III.', 'IV.', 'V.', 'VI.') or ROM.match(runs[0][0]):
                m = re.match(r'^(VI|IV|V|III|II|I|vi|iv|v|iii|ii|i)\s*[\.\)-]?\s*', runs[0][0]); mk = m.group(1) + '.'
                runs[0][0] = runs[0][0][m.end():]
                runs = [[mk, True, False, None], ['\t', False, False, None]] + [x for x in runs if x[0] != '\t']
                if len(runs) > 2: runs[2][0] = runs[2][0].lstrip()
        else:
            runs = [x if x[0] != '\t' else [' ', False, False, None] for x in runs]
        size = 17 if kind == 'ref' else 16 if kind == 'cap' else 21
        xs.append(para(kind, runs, keep=not lastone, size=size))
    return ''.join(xs), imgs, ismath

def full_image(name, docs):
    S = SEG[name]; d = docs.setdefault(S['file'], f.open(S['file']))
    ims = []
    for pn, top, bot in S['segs']:
        pm = d[pn].get_pixmap(clip=f.Rect(S['X0'], top, S['X1'], bot), dpi=220)
        im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        a = im.convert('L').point(lambda v: 255 if v < 235 else 0)
        bb = a.getbbox()
        if bb: ims.append(im.crop((0, max(0, bb[1] - 8), im.width, min(im.height, bb[3] + 10))))
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + 14 * (len(ims) - 1)
    c = Image.new('RGB', (W, H), 'white'); y = 0
    for i in ims: c.paste(i, (0, y)); y += i.height + 14
    b = io.BytesIO(); c.save(b, 'JPEG', quality=86)
    wpt = min(c.width * 72 / 220, 481.9); hpt = c.height * wpt / c.width
    return ['data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), int(wpt * 12700), int(hpt * 12700)]

if __name__ == '__main__':
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    docs = {}; groups = collections.defaultdict(dict)
    for name in SEG:
        if only and not any(name.startswith(o) for o in only): continue
        o = BANK[name]
        try:
            x, imgs, m = convert(name, docs)
            if m or x is None: imgs = {'full': full_image(name, docs)}
        except Exception as e:
            import traceback; print('ERRO', name, repr(e)); x, imgs, m = None, {}, True
        groups[o['b']][name] = {'x': x, 'img': imgs, 'm': bool(m) or x is None}
    for b, v in groups.items():
        json.dump(v, open(f'{OUT}/{b}.json', 'w'), separators=(',', ':'))
    tot = sum(len(v) for v in groups.values()); mm = sum(1 for v in groups.values() for q in v.values() if q['m'])
    print('questões', tot, 'com fórmula/sem texto', mm)
