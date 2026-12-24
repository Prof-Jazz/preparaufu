"""UNESP 1ª fase (adaptado do extrator FUVEST)
FUVEST 1ª fase (PDF com texto) -> fragmentos WordprocessingML por questão, no formato do Banco PREPARA UFU.
Uso: python3 extrai_fuvest.py <ano> <pdf> <saida.json>
Saída: {"<nº>": {"x": wml, "img": {k: dataURI}, "txt": texto plano, "flags": [...]}}
Regras:
- Leitura em duas colunas (faixas de largura total quebram a página em bandas).
- Cabeçalho de questão: número de 2 dígitos em negrito >= 12 pt (com ou sem chaves {..}).
- "Texto para as questões X e Y" / "de X a Y": o texto entra no começo de cada questão do intervalo.
- Tabelas (find_tables) viram w:tbl em texto; figuras, gráficos vetoriais e parágrafos com fórmula
  (fonte matemática ou fração desenhada) viram imagem recortada do PDF em alta resolução.
- Alternativas "(A) ..." viram "A)" + tabulação com recuo deslocado (padrão UFU), mantendo até E.
"""
import pymupdf as f, json, re, sys, io, base64, unicodedata
from xml.sax.saxutils import escape
from PIL import Image

ANO, PDF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
N = lambda s: unicodedata.normalize('NFC', s)
MATHF = re.compile(r'Math|Symbol|MT ?Extra|Euclid|STIX|CMMI|CMSY|CMEX', re.I)
HEADRE = re.compile(r'^QUEST[ÃA]O\s*(\d{1,3})$', re.I)
SHARED_U = re.compile(r'(?:Para responder às questões|Para responder à questão|para responder às questões|para responder à questão)\s*(?:de\s+)?(\d{1,2})(?:\s*(?:e|a|,)\s*(\d{1,2}))?')
SHARED = re.compile(r'^(?:Texto|Textos|Leia o texto|Considere o texto|Texto e imagem|Imagem e texto|Figura e texto|Textos? e figura|Gr[aá]fico e texto)[^\n]{0,40}?quest(?:ões|oes)\s+(?:de\s+)?(\d{1,2})\s*(?:e|a|,)\s*(\d{1,2})', re.I)
ALT = re.compile(r'^\(([A-E])\)\s*')
DPI = 220
d = f.open(PDF)
W = d[0].rect.width
import os
DIG = bool(os.environ.get('DIG'))  # ENEM digital 2020: 1 questão por página, coluna única
MID = W / 2 if not DIG else W * 2
TOPO = 60 if not DIG else 20

def clean(t):
    t = re.sub(r'([ﬁﬂﬀ]) (?=[a-zà-ú])', r'\1', t)  # espaço falso depois da ligadura
    return N(t.replace('\x07', '').replace('\u2002', ' ').replace('\u2009', ' ').replace('¬', ' ').replace('\ufffd', ' ').replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ﬀ', 'ff').replace('', '•'))

def is_bold(s): return bool(s['flags'] & 16) or bool(re.search(r'Bold|Black|Heavy|Semibold|ExtraBold', s['font'], re.I))
def is_ital(s): return bool(s['flags'] & 2) or bool(re.search(r'Italic|Oblique', s['font'], re.I))
def is_math(s):
    if MATHF.search(s['font']): return True
    return any(0x0B00 <= ord(c) <= 0x0DFF or 0x1D400 <= ord(c) <= 0x1D7FF or 0xE000 <= ord(c) <= 0xF8FF for c in s['text'])

# ---------------------------------------------------------------- página -> itens em ordem de leitura
MAPA = None
def decod(pi, s):
    if MAPA is None or not re.fullmatch(r'T\d+', s['font']): return s['text']
    m = MAPA[str(pi)]
    return ''.join(m.get(s['font'] + '|' + c, '\u25a1') if c != ' ' else ' ' for c in s['text'])
import csv
def ocr_words(pi):
    out = []; K = 300 / 72
    for c, x0 in ((0, 28), (1, W / 2 - 2)):
        fn = f'/home/claude/fuv/ocr/c{pi:02d}_{c}.tsv'
        try: rows = list(csv.DictReader(open(fn), delimiter='\t', quoting=csv.QUOTE_NONE))
        except FileNotFoundError: continue
        for row in rows:
            t = (row.get('text') or '').strip()
            if not t or row['conf'] == '-1': continue
            x, y, w, h = (int(row[k]) / K for k in ('left', 'top', 'width', 'height'))
            out.append((f.Rect(x0 + x, 34 + y, x0 + x + w, 34 + y + h), t, float(row['conf'])))
    return out
_FONTS = {}
def _font(name):
    if name in _FONTS: return _FONTS[name]
    F = None
    for pg in range(len(d)):
        for x in d.get_page_fonts(pg):
            if x[3].split('+')[-1] == name:
                try: F = f.Font(fontbuffer=d.extract_font(x[0])[3])
                except Exception: F = None
                break
        if F is not None: break
    _FONTS[name] = F; return F
def fix_zw(spans):
    """Fonte com largura zero nas letras (ENEM 2026, Calibri-Bold): refaz os espaços pela posição das letras."""
    def zwc(c): return c['c'].strip() and c['bbox'][2] - c['bbox'][0] < 0.01
    if not any(zwc(c) for sp in spans for c in sp.get('chars', [])): return spans
    F = _font('Calibri-Bold') or f.Font('hebo')
    out = []; prev = None
    for sp in spans:
        cs = [c for c in sp['chars'] if c['c'].strip()]
        if not cs: continue
        t = ''; x0 = None; x1 = None
        for c in cs:
            adv = (c['bbox'][2] - c['bbox'][0]) if not zwc(c) else F.text_length(c['c'], sp['size'])
            ox = c['origin'][0] if zwc(c) else c['bbox'][0]
            if prev is not None and ox - prev > 0.12 * sp['size']: t += ' '
            t += c['c']; x0 = ox if x0 is None else x0; prev = ox + adv; x1 = prev
        ns = dict(sp); ns['text'] = t; ns['chars'] = [dict(c=ch, bbox=(0, 0, 0, 0), origin=(0, 0)) for ch in t]
        ns['bbox'] = (x0, sp['bbox'][1], x1, sp['bbox'][3]); out.append(ns)
    return out
def page_items(pi):
    p = d[pi]; H = p.rect.height
    spans = []
    if MAPA is not None:
        # 2021: texto vem do OCR (a fonte Type3 do PDF é embaralhada); posições das palavras do OCR
        t3 = [f.Rect(c['bbox']) for b in p.get_text('rawdict')['blocks'] for l in b.get('lines', []) for s0 in l['spans'] if re.fullmatch(r'T\d+', s0['font']) for c in s0['chars']]
        for r, t, conf in ocr_words(pi):
            # só palavras que estão sobre texto Type3 (fora disso é figura/cabeçalho)
            if not any(r.intersects(c) for c in t3): continue
            hh = r.height
            spans.append(dict(t=clean(t) + ' ', r=r, size=10.0, b=False, i=False, m=False, font='OCR', oy=r.y1 - 0.2 * hh, conf=conf))
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            _ls = fix_zw(l['spans'])
            for s in _ls:
                if 'chars' in s: s = dict(s); s['text'] = ''.join(c['c'] for c in s['chars'] if not c.get('synthetic') or True)
                if MAPA is not None and re.fullmatch(r'T\d+', s['font']): continue
                t = clean(s['text'])
                if not t: continue
                r = f.Rect(s['bbox'])
                if s['font'].startswith('C39') or s['size'] < 3: continue
                if s['font'].startswith('Bundesbahn') and t.strip() in ('A','B','C','D','E'):
                    if any(o.get('altL') == t.strip() and abs(o['r'].x0 - r.x0) < 1 and abs(o['r'].y0 - r.y0) < 1 for o in spans): continue
                    spans.append(dict(pn=False, raw=t, t='(' + t.strip() + ') ', r=r, size=s['size'], b=False, i=False, m=False, font='ALT', oy=s['origin'][1], cor=None, altL=t.strip())); continue
                if DIG:
                    md = re.match(r'\s*Quest[ãa]o\s+(\d{1,3})\s*-\s', s['text'])
                    if md:
                        spans.append(dict(pn=False, raw=t, t='QUESTÃO ' + md.group(1), r=r, size=10.0, b=True, i=False, m=False, font='HEAD', oy=s['origin'][1], cor=None)); continue
                    if s['size'] > 12 and re.search(r'Tecnologias', s['text']): continue
                    if s['font'] == 'Arial-BoldMT' and t.strip() in ('A','B','C','D','E') and 100 < r.x0 < 112 and 7.9 < s['size'] < 9:
                        spans.append(dict(pn=False, raw=t, t='(' + t.strip() + ') ', r=r, size=s['size'], b=False, i=False, m=False, font='ALT', oy=s['origin'][1], cor=None, altL=t.strip())); continue
                pn = bool(re.fullmatch(r'\d{1,2}', s['text'].strip())) and s['size'] <= 8.5
                if s['text'].strip().lower() == 'questão' and 'Bold' in s['font']: continue
                import os as _os
                if _os.environ.get('FGV') and re.fullmatch(r'\s*\d{1,2}\s*', s['text']) and 'Bold' in s['font'] and 10.5 <= s['size'] <= 11.5 and (s['bbox'][0] < 50 or 305 < s['bbox'][0] < 320):
                    t = 'QUESTÃO ' + s['text'].strip(); s = dict(s, size=10.0, flags=s.get('flags', 0) | 16)
                if re.match(r'\s*QUEST[ÃA]O\s*\d{1,2}\s*$', s['text']) and s['size'] < 9.5: s = dict(s, size=10.0, flags=s.get('flags', 0) | 16)  # FAMEMA: cabeçalho em 8 pt
                if re.fullmatch(r'\s*\d{2}\s*', s['text']) and 'BoldCondensed' in s['font'] and 8.4 <= s['size'] <= 9.6 and r.y1 < p.rect.height - 30:
                    # FAMERP/FAMEMA: "QUESTÃO" é desenho; só o número vem como texto
                    t = 'QUESTÃO ' + s['text'].strip(); s = dict(s, size=10.0, flags=s.get('flags', 0) | 16); pn = False
                spans.append(dict(pn=pn, raw=s['text'], t=t, r=r, size=s['size'], b=is_bold(s), i=is_ital(s), m=is_math(s), font=s['font'], oy=s['origin'][1], cor=('%06X' % s.get('color', 0)) if s.get('color', 0) not in (0, None) and min(((s.get('color',0) >> 16) & 255, (s.get('color',0) >> 8) & 255, s.get('color',0) & 255)) < 200 and max(abs(((s.get('color',0) >> 16) & 255) - ((s.get('color',0) >> 8) & 255)), abs(((s.get('color',0) >> 8) & 255) - (s.get('color',0) & 255))) > 40 else None))
    # cabeçalho/rodapé
    body = []
    for s in spans:
        if s['r'].y1 < TOPO or s['r'].y0 > H - 42: continue
        if re.search(r'\.indb|\|\s*\d\S* DIA\s*\||CADERNO \d+\s*[|·▪]', s['t']): continue
        body.append(s)
    imgs = []
    for info in p.get_image_info():
        r = f.Rect(info['bbox'])
        if r.width > 8 and r.height > 8 and r.y0 > TOPO - 2 and r.y1 < H - (40 if not DIG else 24) and not (DIG and r.width > 415) and r.x1 > 26 and r.x0 < p.rect.width - 26: imgs.append(r)
    draws = []
    for dr in p.get_drawings():
        r = f.Rect(dr['rect'])
        if r.y1 < (75 if not DIG else 20) or r.y0 > H - 42: continue
        if DIG and r.x0 > 94 and r.x1 < 120 and r.width < 17 and r.height < 17: continue  # círculo da letra
        if DIG and r.width > 415: continue  # faixa e moldura da tela
        if r.width > p.rect.width * 0.9 and r.height > H * 0.8: continue
        if r.x1 < 26 or r.x0 > p.rect.width - 26: continue
        if r.width < 0.5 and r.height < 0.5: continue
        if r.width < 0.6: r = f.Rect(r.x0 - 0.3, r.y0, r.x1 + 0.3, r.y1)
        if r.height < 0.6: r = f.Rect(r.x0, r.y0 - 0.3, r.x1, r.y1 + 0.3)
        draws.append(dict(r=r, fill=dr.get('fill'), w=dr.get('width'), items=len(dr['items']), type=dr.get('type')))
    _al = [(o['r'].x0 + o['r'].x1) / 2 for o in body if o.get('altL')], [(o['r'].y0 + o['r'].y1) / 2 for o in body if o.get('altL')]
    draws = [q for q in draws if not (q['r'].width < 20 and q['r'].height < 20 and any(q['r'].x0 - 2 < x < q['r'].x1 + 2 and q['r'].y0 - 2 < y < q['r'].y1 + 2 and abs((q['r'].x0 + q['r'].x1) / 2 - x) < 5 for x, y in zip(*_al)))]  # círculo da letra (2019)
    try:
        tabs = [t for t in p.find_tables().tables]
    except Exception:
        tabs = []
    return body, imgs, draws, tabs

def col_of(r):
    if r.x0 < MID - 15 and r.x1 > MID + 15: return 2  # largura total
    return 0 if (r.x0 + r.x1) / 2 < MID else 1

# ---------------------------------------------------------------- linhas visuais
def build_lines(spans):
    spans = sorted(spans, key=lambda s: (s['r'].y0, s['r'].x0))
    lines = []
    for s in spans:
        cy = (s['r'].y0 + s['r'].y1) / 2
        best = None
        for L in lines:
            if L['col'] != s['col']: continue
            if abs(s['oy'] - L['oy']) > 3 and (HEADRE.match(re.sub(r'\s', '', s['t'])) or HEADRE.match(re.sub(r'\s', '', ''.join(x['t'] for x in L['spans'])))): continue
            if L['y0'] - 1 <= cy <= L['y1'] + 1 or (s['size'] >= L['size'] * 0.85 and abs(s['oy'] - L['oy']) < 2.5):
                best = L; break
        if best is None:
            lines.append(dict(col=s['col'], y0=s['r'].y0, y1=s['r'].y1, oy=s['oy'], size=s['size'], spans=[s]))
        else:
            best['spans'].append(s)
            if s['size'] > best['size'] * 1.05: best['size'] = s['size']; best['oy'] = s['oy']; best['y0'] = min(best['y0'], s['r'].y0); best['y1'] = max(best['y1'], s['r'].y1)
            elif s['size'] >= best['size'] * 0.9: best['y0'] = min(best['y0'], s['r'].y0); best['y1'] = max(best['y1'], s['r'].y1)
    for L in lines:
        L['spans'].sort(key=lambda s: s['r'].x0)
        L['x0'] = min(s['r'].x0 for s in L['spans'] if s['t'].strip() or True)
        L['x1'] = max(s['r'].x1 for s in L['spans'])
        vis = [s for s in L['spans'] if s['t'].strip()]
        if vis: L['x0'] = min(s['r'].x0 for s in vis); L['x1'] = max(s['r'].x1 for s in vis)
        L['text'] = ''.join(s['t'] for s in L['spans'])
        L['r'] = f.Rect(L['x0'], L['y0'], L['x1'], L['y1'])
    return [L for L in lines if L['text'].strip()]

def line_runs(L):
    """runs [(texto, negrito, itálico, vertAlign)] com sub/sobrescrito pela posição e tamanho"""
    out = []; prev = None
    main = max(s['size'] for s in L['spans'] if s['t'].strip()) if any(s['t'].strip() for s in L['spans']) else L['size']
    base = [s['oy'] for s in L['spans'] if s['size'] >= main * 0.9]
    by = sorted(base)[len(base) // 2] if base else L['oy']
    for s in L['spans']:
        va = None
        if (s['size'] < main * 0.8 or (DIG and s['size'] < main * 0.9 and abs(s['oy'] - by) > 0.8)) and s['t'].strip():
            va = 'superscript' if s['oy'] < by - 1.0 else 'subscript'
        t = s['t']
        if va == 'superscript' and t.strip() in ('o', 'a', 'os', 'as'):
            t = t.replace('o', 'º').replace('a', 'ª'); va = None
        if prev is not None and t and not t[0].isspace() and prev['t'] and not prev['t'][-1].isspace() and s['r'].x0 - prev['r'].x1 > 1.8 and va is None and prev['r'].width > 0.01 and s['r'].width > 0.01:
            out.append((' ', False, False, None))
        out.append((t, ('bu' if s['b'] else 'u') if s.get('u') else s['b'], s['i'], va) + ((s['cor'],) if s.get('cor') else ())); prev = s
    return out

# ---------------------------------------------------------------- WML
def squeeze(runs):
    out = []; last_sp = True
    for r in runs:
        t, b, i, va = r[:4]
        if b not in ('u', 'bu'): t = re.sub(r'[ \u00a0\u2002\u2003\u2007\u2009\x07]+', lambda mm: ' ' if len(mm.group()) > 1 or mm.group() in '\u2002\u2003\x07' else mm.group(), t)
        if last_sp: t = t.lstrip(' \u2009\u00a0\u2007')
        if not t: continue
        out.append((t,) + tuple(r[1:])); last_sp = t.endswith((' ', '\t'))
    if out:
        t = out[-1][0].rstrip(' ')
        out[-1] = (t,) + out[-1][1:]
    return out

def runs_xml(runs, size=21):
    x = []; runs = squeeze(runs)
    for r in runs:
        t, b, i, va = r[:4]; cor = r[4] if len(r) > 4 else None
        t = t.replace('\xad', '')
        if not t: continue
        rp = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>' + ('<w:b/>' if b in (True, 'bu') else '') + ('<w:u w:val="single"/>' if b in ('u', 'bu') else '') + ('<w:i/>' if i else '') + (f'<w:vertAlign w:val="{va}"/>' if va else '') + (f'<w:color w:val="{cor}"/>' if cor else '') + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
        parts = t.split('\t')
        inner = '<w:tab/>'.join(f'<w:t xml:space="preserve">{escape(pp)}</w:t>' for pp in parts)
        x.append(f'<w:r><w:rPr>{rp}</w:rPr>{inner}</w:r>')
    return ''.join(x)

def para(kind, runs, size=21):
    keep = '<w:keepNext/><w:keepLines/>'
    P = {
        'alt': f'{keep}<w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/>',
        'item': f'{keep}<w:spacing w:after="60"/><w:ind w:left="567" w:hanging="454"/><w:jc w:val="both"/>',
        'ref': f'{keep}<w:spacing w:before="40" w:after="140"/><w:jc w:val="right"/>',
        'nota': f'{keep}<w:spacing w:after="20"/><w:jc w:val="both"/>',
        'ctr': f'{keep}<w:spacing w:after="100"/><w:jc w:val="center"/>',
        'img': f'{keep}<w:spacing w:before="60" w:after="80"/><w:jc w:val="center"/>',
        'v': f'{keep}<w:spacing w:after="0"/><w:jc w:val="left"/>',
        'cmd': f'{keep}<w:spacing w:before="120" w:after="120"/><w:jc w:val="both"/>',
        'p': f'{keep}<w:spacing w:after="100"/><w:jc w:val="both"/>',
        'pi': f'{keep}<w:spacing w:after="100"/><w:ind w:firstLine="284"/><w:jc w:val="both"/>',
        'pn': f'{keep}<w:tabs><w:tab w:val="left" w:pos="454"/></w:tabs><w:spacing w:after="60"/><w:ind w:left="454" w:hanging="454"/><w:jc w:val="both"/>',
    }[kind]
    body = runs if isinstance(runs, str) else runs_xml(runs, size)
    return f'<w:p><w:pPr>{P}</w:pPr>{body}</w:p>'

def table_xml(rows, widths, size=19):
    tot = sum(widths) or 1
    tw = [max(300, int(w / tot * 9000)) for w in widths]
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in tw)
    brd = '<w:tblBorders>' + ''.join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')) + '</w:tblBorders>'
    x = f'<w:tbl><w:tblPr><w:tblW w:w="{sum(tw)}" w:type="dxa"/><w:jc w:val="center"/>{brd}<w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
    for row in rows:
        x += '<w:tr>'
        for k, (cell, span) in enumerate(row):
            w = sum(tw[k:k + span])
            ps = ''.join(f'<w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="{al}"/></w:pPr>{runs_xml(r, size)}</w:p>' for al, r in cell) or '<w:p/>'
            x += f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>' + (f'<w:gridSpan w:val="{span}"/>' if span > 1 else '') + f'<w:vAlign w:val="center"/></w:tcPr>{ps}</w:tc>'
        x += '</w:tr>'
    return x + '</w:tbl><w:p><w:pPr><w:spacing w:after="60"/></w:pPr></w:p>'

def crop(pi, rect, photo=False):
    p = d[pi]
    rect = f.Rect(rect) & p.rect
    pm = p.get_pixmap(clip=rect, dpi=DPI)
    im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    b = io.BytesIO()
    if photo: im.save(b, 'JPEG', quality=86); mt = 'image/jpeg'
    else:
        im = im.convert('P', palette=Image.ADAPTIVE, colors=256) if not photo else im
        im.save(b, 'PNG', optimize=True); mt = 'image/png'
    # tamanho na folha (642 px de largura útil): 1 pt do PDF ~ 1,33 px; ampliamos 1,25x, teto 600 px
    wpx = min(600, rect.width * 4 / 3 * 1.25); hpx = rect.height * wpx / rect.width
    return 'data:%s;base64,%s' % (mt, base64.b64encode(b.getvalue()).decode()), int(wpx * 9525), int(hpx * 9525)

TESTLET = {}
def testlet_xml(spans):
    """Página inteira de texto-base com linhas numeradas (testlet do ENEM)."""
    tys = [x['r'] for x in spans if re.sub(r'\s', '', x['t']).startswith('Texto')  and 'para' in x['t'] or re.sub(r'\s', '', x['t']).startswith('Textopara')]
    sp = [x for x in spans if not any(abs((x['r'].y0 + x['r'].y1) / 2 - (r.y0 + r.y1) / 2) < 3 for r in tys)]
    for x in sp: x['col'] = 0
    nums = [x for x in sp if re.fullmatch(r'\s*\d{1,2}\s*', x['t']) and x['b'] and x['r'].x1 < 135]
    ids = set(id(x) for x in nums)
    rest = [x for x in sp if id(x) not in ids]
    Ls = build_lines(rest)
    if not nums: return ''
    y0n = min(x['r'].y0 for x in nums) - 2; y1n = max(x['r'].y1 for x in nums) + 2
    base = min(L['x0'] for L in Ls if y0n <= (L['y0'] + L['y1']) / 2 <= y1n)
    ppr = '<w:pPr><w:keepLines/><w:tabs><w:tab w:val="right" w:pos="340"/><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="0" w:line="252" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/></w:pPr>'
    out = []; head = []; tail = []
    for L in Ls:
        cy = (L['y0'] + L['y1']) / 2
        if cy < y0n: head.append(L); continue
        if cy > y1n: tail.append(L); continue
        n = min(nums, key=lambda x: abs((x['r'].y0 + x['r'].y1) / 2 - cy))
        num = n['t'].strip()
        ind = '<w:r><w:t xml:space="preserve">\u2003\u2003</w:t></w:r>' if L['x0'] > base + 8 else ''
        runs = line_runs(L)
        out.append(f'<w:p>{ppr}<w:r><w:tab/></w:r><w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">{num}</w:t></w:r><w:r><w:tab/></w:r>' + ind + runs_xml(runs, 20) + '</w:p>')
    hx = []; cur = None
    for L in head:
        it = all(s0['i'] for s0 in L['spans'] if s0['t'].strip())
        if cur and cur[0] == it: cur[1].append((' ', False, False, None)); cur[1].extend(line_runs(L))
        else: cur = [it, line_runs(L)]; hx.append(cur)
    hxml = ''.join(para('ctr', r) for _, r in hx)
    tr = []
    for L in tail:
        if tr: tr.append((' ', False, False, None))
        tr += line_runs(L)
    txml = para('ref', tr, 17) if tr else ''
    return hxml + ''.join(out) + '<w:p><w:pPr><w:spacing w:after="60"/></w:pPr></w:p>' + txml

# ---------------------------------------------------------------- fluxo do documento
stream = []  # itens em ordem de leitura: ('line', pi, L) | ('zone', pi, rect, kind, extra)
for pi in range(len(d)):
    spans, imgs, draws, tabs = page_items(pi)
    if pi == 0: continue  # capa
    txt = ' '.join(s['t'] for s in spans)
    mT = re.search(r'Textoparaas\s*Quest[õo]es(?:de)?(\d{1,3})a(\d{1,3})', re.sub(r'\s', '', txt))
    if mT:
        TESTLET[(int(mT.group(1)), int(mT.group(2)))] = testlet_xml(spans)
        continue
    if re.search(r'RASCUNHO|FOLHA DE RESPOSTA|CLASSIFICA[ÇC][ÃA]O PERI[ÓO]DICA|Classifica[çc][ãa]o [Pp]eri[óo]dica|TABELA PERI[ÓO]DICA', txt) and not re.search(r'\(A\)', txt): continue
    for s in spans: s['col'] = col_of(s['r'])
    # zonas: imagens, tabelas, desenhos
    zones = []
    tabrects = []
    for t in tabs:
        r = f.Rect(t.bbox)
        if r.width < 30 or r.height < 12: continue
        if r.width > W * 0.9 or r.height > 600 or r.y0 < 20: continue
        tabrects.append((r, t))
    for r in imgs: zones.append(dict(r=f.Rect(r), kind='fig'))
    colw = MID - 40 if not DIG else 400
    lines = build_lines(spans)
    HB = [L['r'] for L in lines if HEADRE.match(re.sub(r'\s', '', L['text']))]
    zones = [z for z in zones if not any(z['r'].y0 >= h.y0 - 14 and z['r'].y1 <= h.y1 + 14 and z['r'].height < 40 for h in HB)]
    imgs = [r for r in imgs if not any(r.y0 >= h.y0 - 14 and r.y1 <= h.y1 + 14 and r.height < 40 for h in HB)]
    for dr in draws:  # sublinhado de ordinal (º, ª) ou traço curto dentro da altura de uma linha de texto
        r = dr['r']
        if r.height < 2.5 and r.width < 9 and any(L['r'].y0 <= r.y0 and r.y1 <= L['r'].y1 + 1 and L['x0'] - 2 <= r.x0 <= L['x1'] + 2 for L in lines): dr['skip'] = True
    def protegida(L):
        t = L['text'].strip()
        return (HEADRE.match(re.sub(r'\s', '', t)) and L['size'] >= 9.5) or SHARED_U.search(t)
    prot = {k for k, L in enumerate(lines) if protegida(L)}
    boxes = []; ULS = []
    for dr in draws:
        r = dr['r']
        if r.height < 2.5 and r.width < colw * 0.8:
            y = (r.y0 + r.y1) / 2
            on_line = any(L['x0'] - 4 <= r.x0 and r.x1 <= L['x1'] + 40 and abs(L['y1'] - y) < 4.5 for L in lines)
            def frac_side(L, top):
                near = abs(L['y1'] - r.y0) < 7 if top else abs(L['y0'] - r.y1) < 7
                return near and L['x0'] >= r.x0 - 12 and L['x1'] <= r.x1 + 12
            above = any(frac_side(L, True) for L in lines)
            below = any(frac_side(L, False) for L in lines)
            if on_line and not (above and below):
                dr['skip'] = True; ULS.append((r.x0, r.x1, y))
    for dr in draws:
        r = dr['r']
        if dr.get('skip'): continue
        if r.width > 60 and r.height > 18 and dr['items'] <= 4:
            ins = [k for k, L in enumerate(lines) if (r + (-1, -1, 1, 1)).contains(L['r'])]
            if sum(bool(ALT.match(lines[k]['text'].strip())) for k in ins) >= 2: dr['skip'] = True; continue  # retângulo invisível em volta da questão inteira (2018)
            other = [o for o in draws if o is not dr and not o.get('skip') and r.contains(o['r']) and not (o['r'].height < 2.5 or o['r'].width < 2.5) and not (o['fill'] is not None and (o['fill'] == dr['fill'] or min(o['fill']) > 0.85))]
            if ins and not other and not any(r.intersects(im) for im in imgs) and not any(tr.contains(r) or r.contains(tr) for tr, _ in tabrects):
                boxes.append(dict(r=f.Rect(r), kind='box', lines=ins)); dr['skip'] = True
                for o in draws:
                    if o is not dr and (r + (-2, -2, 2, 2)).contains(o['r']): o['skip'] = True
    for sp in spans:
        sp['u'] = any(x0 - 1 <= (sp['r'].x0 + sp['r'].x1) / 2 <= x1 + 1 and 0 <= y - sp['oy'] < 4.5 for x0, x1, y in ULS)
    for dr in draws:
        if dr.get('skip'): continue
        r = dr['r']
        if any(r.intersects(tr + (-2, -2, 2, 2)) for tr, _ in tabrects) and not any(r.intersects(z['r']) for z in zones): continue
        if r.height < 2.5 and r.width > colw * 0.8: continue  # filete separador
        if any(L['y0'] - 9 <= r.y0 and r.y1 <= L['y1'] + 9 and HEADRE.match(re.sub(r'\s', '', L['text'])) for L in lines): continue  # faixa do "QUESTÃO NN"
        if r.width < 2.5 and r.height > 300: continue  # filete vertical entre colunas
        if dr['fill'] and r.width > colw * 0.8 and r.height < 14 and not dr['items'] > 4: continue  # faixa decorativa
        zones.append(dict(r=f.Rect(r), kind='vec'))
    def duas_col(R):  # o retângulo atravessa o meio da página onde há texto corrido nas duas colunas
        if DIG or not (R.x0 < MID - 15 and R.x1 > MID + 15): return False
        c = [0, 0]
        for L in lines:
            if L['col'] in (0, 1) and L['r'].width > 130 and L['r'].y1 > R.y0 and L['r'].y0 < R.y1: c[L['col']] += 1
        return min(c) >= 3
    zones = [z for z in zones if not (duas_col(z['r']) and not print('  zona descartada (atravessa colunas)', pi + 1, [round(v) for v in z['r']], z['kind']))]
    # junta zonas próximas
    changed = True
    while changed:
        changed = False
        for a in range(len(zones)):
            for b in range(a + 1, len(zones)):
                if duas_col(zones[a]['r'] | zones[b]['r']): continue
                if (zones[a]['r'].intersects(zones[b]['r']) and (col_of(zones[a]['r']) == col_of(zones[b]['r']) or (zones[a]['r'] & zones[b]['r']).get_area() > 0.2 * min(zones[a]['r'].get_area(), zones[b]['r'].get_area()))) or ((zones[a]['r'] + (-6, -6, 6, 6)).intersects(zones[b]['r']) and col_of(zones[a]['r']) == col_of(zones[b]['r'])):
                    zones[a]['r'] |= zones[b]['r']
                    if zones[b]['kind'] == 'fig': zones[a]['kind'] = 'fig'
                    zones.pop(b); changed = True; break
            if changed: break
    # tabelas: linhas dentro delas saem do fluxo de texto
    used = set(prot)
    for bx in boxes: used.update(bx['lines'])
    tabzones = []
    for tr, t in tabrects:
        inside = [k for k, L in enumerate(lines) if tr.contains(L['r'].irect.rect if hasattr(L['r'], 'irect') else L['r']) or (tr + (-1, -1, 1, 1)).contains(L['r'])]
        has_img = any(tr.intersects(r) for r in imgs)
        if has_img: zones.append(dict(r=f.Rect(tr), kind='fig')); continue
        tabzones.append(dict(r=f.Rect(tr), kind='tab', t=t, lines=inside)); used.update(inside)
    # zona vetorial: absorve rótulos de texto que a tocam
    fz = []
    for z in zones:
        r = f.Rect(z['r'])
        if z['kind'] == 'vec':
            # um único retângulo com borda e só texto dentro = caixa (Note e adote): vira tabela de 1 célula
            ins = [k for k, L in enumerate(lines) if k not in used and (r + (-1, -1, 1, 1)).contains(L['r'])]
            small_lines = r.height < 3 or r.width < 3
            if small_lines and ins == []:
                # linha solta (fração, sublinhado): absorve as linhas de texto vizinhas
                pass
        grow = True
        while grow:
            grow = False
            for k, L in enumerate(lines):
                if k in used: continue
                if (r + (-3, -3, 3, 3)).intersects(L['r']):
                    # só absorve texto que está majoritariamente dentro (rótulos) ou é curto
                    inter = (r & L['r']).get_area() / max(1, L['r'].get_area())
                    cx, cy = (L['r'].x0 + L['r'].x1) / 2, (L['r'].y0 + L['r'].y1) / 2
                    if inter > 0.35 or (L['r'].width < 120 and (r + (-6, -6, 6, 6)).contains(f.Point(cx, cy))) or (z['kind'] == 'vec' and r.height < 4):
                        r |= L['r']; used.add(k); grow = True
        z['r'] = r; fz.append(z)
    # segunda junção: pedaços do mesmo gráfico (eixos, rótulos, legendas) separados por pouco espaço
    changed = True
    while changed:
        changed = False
        for a in range(len(fz)):
            for b in range(a + 1, len(fz)):
                A, B = fz[a]['r'], fz[b]['r']
                ca, cb = col_of(A), col_of(B)
                if duas_col(A | B): continue
                if A.intersects(B) or ((ca == cb or 2 in (ca, cb)) and (A + (-16, -16, 16, 16)).intersects(B)):
                    fz[a]['r'] = A | B
                    if fz[b]['kind'] == 'fig': fz[a]['kind'] = 'fig'
                    fz.pop(b); changed = True; break
            if changed: break
    for z in fz:
        for k, L in enumerate(lines):
            if k not in used and (z['r'] + (-1, -1, 1, 1)).contains(L['r']): used.add(k)
    # caixa de texto = zona vetorial cujas linhas absorvidas são texto corrido sem figura -> tabela de 1 célula
    for z in fz:
        z['lines'] = [k for k, L in enumerate(lines) if (z['r'] + (-1, -1, 1, 1)).contains(L['r'])]
    # ordem de leitura por bandas
    items = []
    for k, L in enumerate(lines):
        if k in used: continue
        items.append(dict(kind='line', r=L['r'], col=L['col'], L=L))
    for z in fz + tabzones + boxes:
        items.append(dict(kind=z['kind'], r=z['r'], col=col_of(z['r']), z=z, lines=[lines[k] for k in z.get('lines', [])]))
    for k in prot: items.append(dict(kind='line', r=lines[k]['r'], col=lines[k]['col'], L=lines[k]))
    for it in items:
        if it['col'] == 2:
            others = [o for o in items if o['col'] != 2 and o['r'].y0 < it['r'].y1 - 2 and o['r'].y1 > it['r'].y0 + 2 and not it['r'].contains(o['r'])]
            if others: it['col'] = 0 if (it['r'].x0 + it['r'].x1) / 2 < MID else 1
    full = sorted([it for it in items if it['col'] == 2], key=lambda it: it['r'].y0)
    bands = []; y = 0
    for it in full:
        bands.append((y, it['r'].y0)); bands.append(('F', it)); y = it['r'].y1
    bands.append((y, 1e9))
    for bd in bands:
        if bd[0] == 'F':
            stream.append((pi, bd[1])); continue
        y0, y1 = bd
        for c in (0, 1):
            sel = [it for it in items if it['col'] == c and y0 - 2 <= (it['r'].y0 + it['r'].y1) / 2 <= y1 + 2]
            sel.sort(key=lambda it: (it['r'].y0, it['r'].x0))
            for it in sel: stream.append((pi, it))

# ---------------------------------------------------------------- divide em questões
def head_of(it):
    if it['kind'] != 'line': return None
    L = it['L']; t = L['text'].strip()
    m = HEADRE.match(re.sub(r'\s', '', t))
    if m and any(s['b'] for s in L['spans'] if s['t'].strip()) and L['size'] >= 9.5: return int(m.group(1))
    return None

Q = {}; cur = None; shared = None; sh_rng = None
SHPAT = re.compile(r'(?:,\s*|\s+)?para\s+r-?\s*e-?\s*s-?\s*p-?\s*o-?\s*n-?\s*d-?\s*e-?\s*r\s+(?:à|a)s?\s+q-?\s*u-?\s*e-?\s*s-?\s*t(?:ões|ão)\s*(?:de\s+)?(\d{1,2})(?:\s*(?:e|a|,)\s*(\d{1,2}))?\s*,?', re.I)
SHB = {}
for pi0 in range(len(d)):
    for bk in d[pi0].get_text('blocks'):
        tt = re.sub(r'\s+', ' ', bk[4])
        if re.match(r'\s*\(?[A-E]\)', tt): continue
        mm = SHPAT.search(tt)
        if False and mm and len(tt) < 600: SHB.setdefault(pi0, []).append([f.Rect(bk[:4]), int(mm.group(1)), int(mm.group(2) or mm.group(1)), False])
def sh_block(pi, it):
    if it['kind'] != 'line': return None
    r = it['L']['r']; c = f.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
    for bk in SHB.get(pi, []):
        if (bk[0] + (-2, -2, 2, 2)).contains(c): return bk
    return None
sl = list(stream); k = 0; stream2 = []
while k < len(sl):
    pi, it = sl[k]; bk = sh_block(pi, it)
    if bk is None or bk[3]:
        stream2.append((pi, it)); k += 1; continue
    bk[3] = True; grp = []
    while k < len(sl) and sh_block(*sl[k]) is bk: grp.append(sl[k]); k += 1
    # texto concatenado com mapa de caracteres
    S = ''; MP = []
    for gi, (_, g) in enumerate(grp):
        for si, sp in enumerate(g['L']['spans']):
            for ci, ch in enumerate(sp['t']): S += ch; MP.append((gi, si, ci))
        S += '\n'; MP.append(None)
    mm = SHPAT.search(S)
    dele = set(MP[j] for j in range(mm.start(), mm.end()) if MP[j]) if mm else set()
    start = mm is not None and not S[:mm.start()].strip()
    newg = []
    for gi, (gpi, g) in enumerate(grp):
        L = dict(g['L']); sps = []
        for si, sp in enumerate(L['spans']):
            t = ''.join(ch for ci, ch in enumerate(sp['t']) if (gi, si, ci) not in dele)
            if t: sps.append(dict(sp, t=t))
        if not ''.join(x['t'] for x in sps).strip(): continue
        L['spans'] = sps; L['text'] = ''.join(x['t'] for x in sps)
        if newg and re.match(r'\s*[.,;:]', L['text']):
            PL = newg[-1][1]['L']
            PL['spans'] = [dict(x) for x in PL['spans']]
            for x in reversed(PL['spans']):
                if x['t'].strip(): x['t'] = x['t'].rstrip(); break
                x['t'] = ''
            sps[0] = dict(sps[0], t=sps[0]['t'].lstrip())
            PL['spans'] += sps; PL['text'] = ''.join(x['t'] for x in PL['spans']); continue
        newg.append((gpi, dict(g, L=L)))
    if start and newg:
        L = newg[0][1]['L']
        for x in L['spans']:
            st = x['t'].lstrip()
            if st:
                x['t'] = st[0].upper() + st[1:]; break
            x['t'] = ''
        L['text'] = ''.join(x['t'] for x in L['spans'])
    stream2.append(('SH', (bk[1], bk[2])))
    stream2.extend(newg)
stream = stream2
blocks = []; LEM = None
SHX = re.compile(r'^Texto\s+para\s+as\s+Quest[õo]es\s+(?:de\s+)?(\d{1,3})\s+a\s+(\d{1,3})\.?$', re.I)
for pi, it in stream:
    if pi == 'SH':
        cur = dict(rng=it, items=[]); blocks.append(('s', cur)); continue
    if it['kind'] == 'line':
        tl = re.sub(r'\s+', ' ', it['L']['text']).strip()
        if re.search(r'op[çc][ãa]o\s+espanhol', tl, re.I) and tl.lower().startswith('quest'): LEM = 'E'; cur = None; continue
        if re.search(r'op[çc][ãa]o\s+ingl[êe]s', tl, re.I) and tl.lower().startswith('quest'): LEM = 'I'; cur = None; continue
        if re.fullmatch(r'Quest[õo]es de \d{1,3} a \d{1,3}', tl, re.I) or re.fullmatch(r'[A-ZÇÃÕÁÉÍÓÚÂÊÔ, ]+ E SUAS TECNOLOGIAS( E REDA[ÇC][ÃA]O)?', tl):
            if not tl.startswith('Questões de 01'): LEM = None
            cur = None; continue
        if re.search(r'^(PROPOSTA DE REDA[ÇC][ÃA]O|INSTRU[ÇC][ÕO]ES PARA A REDA[ÇC][ÃA]O|REDA[ÇC][ÃA]O)$', tl): cur = None; continue
        mx = SHX.match(tl)
        if mx: cur = dict(rng=(int(mx.group(1)), int(mx.group(2))), items=[]); blocks.append(('s', cur)); continue
    h = head_of(it)
    if h is not None:
        if h <= 5 and (LEM == 'E' or any(t0 == 'q' and b0['n'] == h for t0, b0 in blocks)): h += 200
        cur = dict(n=h, items=[]); blocks.append(('q', cur)); continue
    if cur is None: continue
    cur['items'].append((pi, it))

shared_for = {}
for tp, bl in blocks:
    if tp == 's':
        a, b = bl['rng']
        for n in range(a, b + 1): shared_for[n] = bl['items']

# ---------------------------------------------------------------- monta cada questão
def build(items, nq):
    xml = []; img = {}; txt = []; flags = []
    cols = {}
    for pi, it in items:
        if it['kind'] == 'line': cols.setdefault((pi, it['col']), []).append(it['L'])
    def colbounds(pi, c):
        Ls = cols.get((pi, c), [])
        if not Ls: return ((34, MID - 10) if not DIG else (98, 498)) if c == 0 else (MID + 15, W - 32)
        xs0 = sorted(L['x0'] for L in Ls); xs1 = sorted(L['x1'] for L in Ls)
        return xs0[len(xs0) // 10] if len(xs0) > 3 else xs0[0], xs1[-1]
    paras = []  # (kind, runs, meta)
    def flush(cur):
        if cur and cur['runs']:
            if cur.get('small') and cur['kind'] == 'p' and re.search(r'Dispon[ií]vel|Acesso|Adaptado|In:|Editora|Anais|\d{4}\.|p\.\s*\d|[A-ZÀ-Ý]{3,},\s', ''.join(r[0] for r in cur['runs'])): cur['kind'] = 'ref'
            paras.append(cur)
    cur = None; prev = None
    imgk = 0
    for pi, it in items:
        if it['kind'] == 'box':
            flush(cur); cur = None; prev = None
            Ls = sorted(it['lines'], key=lambda L: L['y0']); cell = []; pv = None
            for L in Ls:
                if pv is None or L['y0'] - pv['y1'] > 3 or pv['x1'] < it['r'].x1 - 30:
                    cell.append(['left', []])
                else: cell[-1][1].append((' ', False, False, None))
                cell[-1][1] += line_runs(L); pv = L
            if any(s2['m'] for L in Ls for s2 in L['spans']):
                uri, cx, cy = crop(pi, it['r'] + (-2, -2, 2, 2), False); k = f'f{imgk}'; imgk += 1; img[k] = uri
                paras.append(dict(kind='img', xml=para('img', f'{{{{IMG:{k}:{cx}:{cy}}}}}'), txt='')); continue
            paras.append(dict(kind='tbl', xml=table_xml([[(cell, 1)]], [1], 19).replace('w:w="9000"', 'w:w="7600"'), txt=' '.join(''.join(r[0] for r in rr) for _, rr in cell)))
            continue
        if it['kind'] in ('fig', 'vec', 'tab'):
            flush(cur); cur = None; prev = None
            z = it['z']
            if it['kind'] == 'tab':
                t = z['t']
                try:
                    rows = build_table(pi, t)
                    paras.append(dict(kind='tbl', xml=table_xml(*rows), txt=' '.join(' '.join(''.join(r[0] for r in rr) for _, rr in cell) for row in rows[0] for cell, _ in row)))
                    continue
                except Exception as e:
                    flags.append('tabela-imagem')
            r = z['r'] + (-3, -3, 3, 3)
            photo = it['kind'] == 'fig' and r.width * r.height > 9000
            uri, cx, cy = crop(pi, r, photo)
            k = f'f{imgk}'; imgk += 1; img[k] = uri
            paras.append(dict(kind='img', xml=para('img', f'{{{{IMG:{k}:{cx}:{cy}}}}}'), txt=''))
            continue
        L = it['L']
        x0, x1 = colbounds(pi, it['col']) if it['col'] != 2 else (34, W - 32)
        t = L['text'].strip()
        if re.fullmatch(r'[#*_\-–—=~.\s]{3,}', t): continue
        math = any(s['m'] and s['t'].strip() for s in L['spans'])
        if math: flags.append('formula')
        m = ALT.match(t)
        pnum = None
        vis = [s2 for s2 in L['spans'] if s2['t'].strip()]
        if len(vis) > 1 and vis[0].get('pn') and vis[1].get('raw', '').lstrip(' ').startswith('\u2002'):
            pnum = vis[0]['t'].strip(); L = dict(L, spans=[s2 for s2 in L['spans'] if s2 is not vis[0]]); L['text'] = ''.join(s2['t'] for s2 in L['spans']); t = L['text'].strip()
        nota = len(vis) > 1 and vis[0]['size'] <= 7.2 and re.fullmatch(r'\d{1,2}|\*', vis[0]['t'].strip()) and vis[0]['r'].x0 <= x0 + 4 and not pnum
        same_seg = prev is not None and prev.get('pi') == pi and prev.get('col') == it['col']
        gap = (L['y0'] - prev['y1']) if same_seg else 99
        if prev is not None and not same_seg and cur is not None and cur['kind'] in ('p', 'pn') and not pnum and not m and L['x0'] <= x0 + 4 and not re.search(r'[.!?:”"»)]\s*$', ''.join(r[0] for r in cur['runs'])): gap = 0; short_prev_override = True
        else: short_prev_override = False
        short_prev = prev is not None and prev['x1'] < x1 - 28
        indent = L['x0'] > x0 + 6
        centered = L['x0'] > x0 + 30 and L['x1'] < x1 - 30 and abs((L['x0'] - x0) - (x1 - L['x1'])) < 12
        right = L['x0'] > x0 + 40 and L['x1'] > x1 - 6 and L['size'] <= 9.5 and not centered
        small = L['size'] <= 8.6
        if short_prev_override: short_prev = False
        newp = cur is None or bool(pnum) or bool(nota) or m or gap > max(4.5, L['size'] * 0.55) or (short_prev and not (cur and cur['kind'] == 'alt' and indent)) or centered or right or (cur and cur['kind'] in ('ctr', 'ref') and not (small and cur['kind'] == 'ref')) or (math != (cur and cur.get('math', False)))
        if cur and cur['kind'] in ('p', 'pn') and indent and not centered and not right and not short_prev_override and L['x0'] < x0 + 30 and cur['lines'] and L['x0'] > cur['lines'][-1]['x0'] + 6 and cur['lines'][-1]['x1'] > x1 - 28: newp = True
        if cur and cur['kind'] == 'alt' and not m and indent and gap < 6 and not math: newp = False
        if cur and cur.get('small') and small and gap < 5 and not m and not math and not nota: newp = False
        if cur and cur['kind'] == 'nota' and not nota and not m and gap < 5 and not math: newp = False
        if cur and not m and not math and not cur.get('math') and abs(L['size'] - cur['size']) > 1.2: newp = True  # ENEM: referência (8 pt) x texto/comando (10 pt)
        if newp:
            flush(cur)
            kind = 'alt' if m else ('ref' if (right or (small and re.search(r'Dispon[ií]vel|Acesso|Adaptado|In:|Editora|\d{4}\.\s*$|p\.\s*\d', t))) else ('ctr' if centered else 'p'))
            cur = dict(kind=kind, runs=[], lines=[], math=math, size=L['size'], pi=pi, small=small, cb=(x0, x1))
            if pnum: cur['kind'] = 'pn'; cur['num'] = pnum
            if nota: cur['kind'] = 'nota'
            if kind == 'p' and indent and not pnum and not nota: cur['ind'] = True
            if m:
                runs = line_runs(L)
                # tira "(A) "
                rest = re.sub(r'^\s*[\(\[]?[A-E]\)\s*', '', ''.join(r[0] for r in runs), count=1)
                # remonta: remove o prefixo dos primeiros runs
                cut = len(''.join(r[0] for r in runs)) - len(rest); nr = []
                for r in runs:
                    if cut >= len(r[0]): cut -= len(r[0]); continue
                    nr.append((r[0][cut:],) + r[1:]); cut = 0
                cur['runs'] = [(m.group(1) + ')\t', False, False, None)] + nr
                cur['lines'].append(L); prev = dict(y1=L['y1'], x1=L['x1'], pi=pi, col=it['col']); continue
        else:
            # junção de linha: hífen de translineação
            last = cur['runs'][-1][0] if cur['runs'] else ''
            first = L['text'].lstrip()
            if last.rstrip().endswith('\xad'):
                rr = cur['runs'][-1]; cur['runs'][-1] = (rr[0].rstrip()[:-1] + '\u0000',) + rr[1:]
            elif re.search(r'\w-$', last.rstrip()) and first[:1] == '-':
                rr = cur['runs'][-1]; cur['runs'][-1] = (rr[0].rstrip(),) + rr[1:]
                lr = line_runs(L)
                for j, x in enumerate(lr):
                    if x[0].strip():
                        lr[j] = (x[0].lstrip()[1:],) + x[1:]; break
                    lr[j] = ('',) + x[1:]
                cur['runs'] += lr; cur['lines'].append(L); prev = dict(y1=L['y1'], x1=L['x1'], pi=pi, col=it['col']); continue
            elif re.search(r'[a-záéíóúâêôãõç]-$', last.rstrip()) and first[:1].islower():
                rr = cur['runs'][-1]; cur['runs'][-1] = (rr[0].rstrip()[:-1] + '\u0000',) + rr[1:]
            elif re.search(r'\w-$', last.rstrip()) and first[:1].isupper():
                rr = cur['runs'][-1]; cur['runs'][-1] = (rr[0].rstrip(),) + rr[1:]
            elif last and not last.endswith((' ', '\t')):
                cur['runs'].append((' ', False, False, None))
        cur['runs'] += line_runs(L); cur['lines'].append(L)
        prev = dict(y1=L['y1'], x1=L['x1'], pi=pi, col=it['col'])
    flush(cur)
    ativo = False
    for P in paras:
        k = P['kind']
        if k == 'pn': ativo = True
        elif k in ('ref', 'alt', 'nota'): ativo = False
        elif k == 'p' and ativo and not P.get('math') and not P.get('small'): P['kind'] = 'pn'; P['num'] = None
    # título (tudo em negrito, centrado) e versos (4+ linhas curtas seguidas, um parágrafo por linha)
    for P in paras:
        if P['kind'] == 'p' and P.get('lines') and not P.get('math') and len(P['lines']) <= 2 and 'cb' in P:
            vis = [r for r in P['runs'] if r[0].strip()]
            g = [(L['x0'] - P['cb'][0], P['cb'][1] - L['x1']) for L in P['lines']]
            if vis and all(r[1] in (True, 'bu') for r in vis) and all(abs(e - d_) < 16 and e > 3 for e, d_ in g) and len(''.join(r[0] for r in vis)) > 9: P['kind'] = 'ctr'; P.pop('ind', None)
    def linha_curta(P):
        if P['kind'] not in ('p', 'ctr') or not P.get('lines') or len(P['lines']) != 1 or P.get('math') or P.get('small') or 'cb' not in P: return False
        if all(r[1] in (True, 'bu') for r in P['runs'] if r[0].strip()): return False
        return P['lines'][0]['x1'] < P['cb'][1] - 14
    np_ = []; i_ = 0
    while i_ < len(paras):
        j_ = i_
        while j_ < len(paras) and linha_curta(paras[j_]): j_ += 1
        if j_ - i_ >= 4:
            G = [paras[k]['lines'][0]['y0'] - paras[k - 1]['lines'][0]['y1'] if paras[k]['pi'] == paras[k - 1]['pi'] and paras[k]['lines'][0]['y0'] > paras[k - 1]['lines'][0]['y0'] else None for k in range(i_ + 1, j_)]
            gs = sorted(g for g in G if g is not None); med = gs[len(gs) // 2] if gs else 0
            mx0 = min(paras[k]['lines'][0]['x0'] for k in range(i_, j_))
            for k in range(i_, j_):
                P = paras[k]
                if k > i_ and G[k - i_ - 1] is not None and G[k - i_ - 1] > med + 3.5: np_.append(dict(kind='tbl', xml='<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="0"/></w:pPr></w:p>', txt=''))
                P['kind'] = 'v'; np_.append(P)
            i_ = j_
        else:
            np_.append(paras[i_]); i_ += 1
    paras = np_
    # gera xml
    for P in paras:
        if P['kind'] in ('tbl', 'img'):
            xml.append(P['xml']); txt.append(P['txt']); continue
        runs = []
        for r in P['runs']:
            t = r[0]
            if '\u0000' in t: t = t.replace('\u0000', '')  # hífen removido; a próxima linha cola direto
            runs.append((t,) + r[1:])
        # remove espaço depois de hífen removido
        merged = []
        for r in runs:
            if merged and merged[-1][0] == '' : merged.pop()
            merged.append(r)
        runs = merged
        # tira espaços duplicados e das pontas
        s = ''.join(r[0] for r in runs)
        if P.get('math'):
            # parágrafo com fórmula: imagem do trecho
            rr = f.Rect(P['lines'][0]['r'])
            for L in P['lines']: rr |= L['r']
            uri, cx, cy = crop(P['pi'], rr + (-2, -2, 2, 2), False)
            k = f'f{imgk}'; imgk += 1; img[k] = uri
            kind = 'alt' if P['kind'] == 'alt' else 'img'
            if kind == 'alt':
                letter = runs[0][0]
                # recorta só a parte depois do "(A)"
                L0 = P['lines'][0]; xs = [s2['r'].x0 for s2 in L0['spans'] if s2['t'].strip() and not re.match(r'^\(?[A-E]\)?$', s2['t'].strip())]
                if xs: rr.x0 = min(xs) - 1
                uri, cx, cy = crop(P['pi'], rr + (-1, -2, 2, 2), False); img[k] = uri
                xml.append(para('alt', runs_xml([(letter, False, False, None)]) + f'{{{{IMG:{k}:{cx}:{cy}}}}}'))
            else:
                xml.append(para('img', f'{{{{IMG:{k}:{cx}:{cy}}}}}'))
            txt.append(s); continue
        if P['kind'] == 'pn':
            num = P.get('num')
            pre = [((num or ''), False, False, None), ('\t', False, False, None)]
            xml.append(para('pn', runs_xml([(num, False, False, None)], 15).replace('</w:t></w:r>', '</w:t></w:r><w:r><w:tab/></w:r>', 1) + runs_xml(runs, 21) if num else '<w:r><w:tab/></w:r>' + runs_xml(runs, 21))); txt.append(s); continue
        if P['kind'] == 'nota':
            xml.append(para('nota', runs, 17)); txt.append(s); continue
        size = 21 if P['kind'] != 'ref' else 17
        if P['kind'] == 'p' and P['size'] <= 8.6: size = 18
        xml.append(para('pi' if P['kind'] == 'p' and P.get('ind') else P['kind'], runs, size)); txt.append(s)
    # espaçamento padrão UFU: linha em branco antes das alternativas
    out = []; first_alt = True
    for k, x in enumerate(xml):
        if '<w:tab w:val="left" w:pos="397"/>' in x and first_alt:
            out.append('<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr></w:p>'); first_alt = False
        out.append(x)
    return ''.join(out), img, re.sub(r'\s+', ' ', ' '.join(txt)).strip(), sorted(set(flags))

def build_table(pi, t):
    p = d[pi]
    spans = [s for s in page_items(pi)[0]]
    rows = []; widths = None
    for row in t.rows:
        cells = []
        for c in row.cells:
            if c is None: continue
            cells.append(c)
        if widths is None: widths = [c[2] - c[0] for c in cells]
        R = []
        for c in cells:
            cr = f.Rect(c)
            ss = [s for s in spans if cr.contains(f.Point((s['r'].x0 + s['r'].x1) / 2, (s['r'].y0 + s['r'].y1) / 2))]
            for s in ss: s['col'] = 0
            Ls = build_lines(ss)
            paras = []; curp = None; prevL = None
            for L in Ls:
                al = 'center' if (L['x0'] - cr.x0 > 4 and cr.x1 - L['x1'] > 4 and abs((L['x0'] - cr.x0) - (cr.x1 - L['x1'])) < 8) else 'left'
                if curp is None or (prevL and L['y0'] - prevL['y1'] > 4):
                    curp = [al, []]; paras.append(curp)
                else:
                    last = curp[1][-1][0] if curp[1] else ''
                    if re.search(r'[a-záéíóúâêôãõç]-$', last.rstrip()) and L['text'].lstrip()[:1].islower():
                        rr = curp[1][-1]; curp[1][-1] = (rr[0].rstrip()[:-1],) + rr[1:]
                    else: curp[1].append((' ', False, False, None))
                curp[1] += line_runs(L); prevL = L
            R.append(([(a, r) for a, r in paras], 1))
        # colspan: se a linha tem menos células que a grade
        rows.append(R)
    ncol = max(len(r) for r in rows)
    for r in rows:
        if len(r) < ncol:
            r[-1] = (r[-1][0], ncol - len(r) + 1)
    if any(any(s['m'] for s in spans if f.Rect(t.bbox).contains(s['r'])) for _ in [0]): raise ValueError('math in table')
    return rows, widths

res = {}
for tp, bl in blocks:
    if tp != 'q': continue
    n = bl['n']
    items = (shared_for.get(n, []) or []) + bl['items']
    x, img, txt, flags = build(items, n)
    for (ta, tb), tx in TESTLET.items():
        if ta <= n <= tb:
            x = tx + x; flags.append('testlet')
    reg = {}
    for pi, it in items:
        k = f"{pi}|{it['col'] if it['col'] != 2 else 'w'}"
        r = f.Rect(it['r']); reg[k] = list(f.Rect(reg[k]) | r) if k in reg else list(r)
    if n in shared_for: flags.append('texto-compartilhado')
    res[str(n)] = dict(x=x, img=img, txt=txt, flags=flags, reg=reg)
json.dump(res, open(OUT, 'w'), ensure_ascii=False)
print(ANO, len(res), 'questões;', sum(1 for v in res.values() if v['img']), 'com imagem;', sum(1 for v in res.values() if 'formula' in v['flags']), 'com fórmula')
ks=[int(k) for k in res if int(k)<200]
miss = [n for n in range(min(ks), max(ks) + 1) if str(n) not in res]
print('faltando:', miss)
