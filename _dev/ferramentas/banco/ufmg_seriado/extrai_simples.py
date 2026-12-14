"""Extrator simples (uma coluna) para UERJ (camada de texto) e ITA (OCR).
Uso: extrai_simples.py <modo uerj|ita> <pdf> <saida.json> [pagina_inicial]
Saída: {"<n>": {"x": WML, "img": {fN: dataURL}, "txt": texto, "flags": [], "reg": {"pag|k": [x0,y0,x1,y1]}}}
Regras:
- questão = do cabeçalho até o próximo cabeçalho (atravessa páginas);
- o que vem depois das alternativas completas de uma questão (ou antes da 1ª questão da seção) é texto
  compartilhado: entra no início das questões seguintes da mesma seção (texto "principal" da seção + texto "local" mais recente);
- UERJ: seção de língua estrangeira FRANCÊS é ignorada; ESPANHOL recebe número + 50 (ex.: 23 -> 73);
- linhas numeradas na margem (UERJ) saem uma por parágrafo, com o número a cada 5 linhas.
"""
import sys, re, io, json, base64, statistics, unicodedata
import pymupdf as f
from PIL import Image
from xml.sax.saxutils import escape

MODO, PDF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
P0 = int(sys.argv[4]) if len(sys.argv) > 4 else 1
d = f.open(PDF)
NALT = 4 if MODO in ('uerj', 'ufmg') else 5
LAST = 'ABCDE'[NALT - 1]
DPI = 150

# ------------------------------------------------------------------ spans
BOLDRE = re.compile(r'Bold|Black|Heavy|Semibold|Demi', re.I)
ITRE = re.compile(r'Ital|Oblique|-It\b|It$', re.I)

def spans_texto(pi):
    p = d[pi]; out = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].replace('­', '')
                if not t.strip(): continue
                out.append(dict(t=t, r=f.Rect(s['bbox']), size=s['size'], b=bool(BOLDRE.search(s['font'])) or bool(s['flags'] & 16),
                                i=bool(ITRE.search(s['font'])) or bool(s['flags'] & 2), oy=s['origin'][1], font=s['font']))
    return out

_ocr_cache = {}
def spans_ocr(pi):
    import pytesseract
    p = d[pi]; K = 300 / 72
    pm = p.get_pixmap(dpi=300); im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    df = pytesseract.image_to_data(im, lang='por', config='--psm 4', output_type=pytesseract.Output.DICT)
    out = []
    for k in range(len(df['text'])):
        t = (df['text'][k] or '').strip()
        if not t or float(df['conf'][k]) < 0: continue
        x, y, w, h = df['left'][k] / K, df['top'][k] / K, df['width'][k] / K, df['height'][k] / K
        out.append(dict(t=t + ' ', r=f.Rect(x, y, x + w, y + h), size=10.5, b=False, i=False, oy=y + h * 0.85, font='OCR',
                        key=(df['block_num'][k], df['par_num'][k], df['line_num'][k])))
    _ocr_cache[pi] = (im, out)
    return out

# ------------------------------------------------------------------ linhas
def linhas(spans):
    if not spans: return []
    big = sorted(s['size'] for s in spans)[len(spans) // 2]
    principais = [s for s in spans if s['size'] >= big * 0.78]
    peq = [s for s in spans if s not in principais]
    principais.sort(key=lambda s: ((s['r'].y0 + s['r'].y1) / 2, s['r'].x0))
    L = []
    def junta(ln, s):
        ln['sp'].append(s)
        if s['size'] >= ln['size'] * 0.9:
            ln['y0'] = min(ln['y0'], s['r'].y0); ln['y1'] = max(ln['y1'], s['r'].y1)
        ln['size'] = max(ln['size'], s['size'])
    for s in principais:
        cy = (s['r'].y0 + s['r'].y1) / 2; best = None
        for ln in L[-8:]:
            if ln['y0'] - 1.5 <= cy <= ln['y1'] + 1.5 and not s['size'] > ln['size'] * 1.6: best = ln
        if best is None: L.append(dict(sp=[s], y0=s['r'].y0, y1=s['r'].y1, size=s['size']))
        else: junta(best, s)
    for s in sorted(peq, key=lambda s: s['r'].y0):
        cy = (s['r'].y0 + s['r'].y1) / 2
        cand = [ln for ln in L if ln['y0'] - 4 <= cy <= ln['y1'] + 3 and min(abs(s['r'].x0 - t['r'].x1) for t in ln['sp']) < 40]
        if cand: cand[0]['sp'].append(s)
        else:
            best = None
            for ln in L:
                if ln.get('peq') and ln['y0'] - 1.5 <= cy <= ln['y1'] + 1.5: best = ln
            if best: junta(best, s)
            else: L.append(dict(sp=[s], y0=s['r'].y0, y1=s['r'].y1, size=s['size'], peq=True))
    for ln in L:
        ln['sp'].sort(key=lambda s: s['r'].x0)
        ln['x0'] = min(s['r'].x0 for s in ln['sp']); ln['x1'] = max(s['r'].x1 for s in ln['sp'])
        ln['text'] = junta_txt(ln['sp'])
    return sorted(L, key=lambda l: l['y0'])

def junta_txt(sp):
    t = ''; last = None
    for s in sp:
        if last is not None and s['r'].x0 - last.x1 > 1.8 and not t.endswith(' ') and not s['t'].startswith(' '): t += ' '
        t += s['t']; last = s['r']
    return t

# ------------------------------------------------------------------ acentos do LaTeX (camada de texto do ITA, não usada com OCR)
def fix_acc(t):
    return unicodedata.normalize('NFC', t)

# ------------------------------------------------------------------ figuras
def crop(pi, rect, photo=False):
    p = d[pi]; rect = f.Rect(rect) & p.rect
    pm = p.get_pixmap(clip=rect, dpi=DPI); im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    wpx = min(600, rect.width * 4 / 3 * 1.1); hpx = rect.height * wpx / rect.width
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), int(wpx * 9525), int(hpx * 9525)

def une(rs, pad):
    rs = [f.Rect(r) for r in rs]; mud = True
    while mud:
        mud = False; out = []
        for r in rs:
            for o in out:
                if (o + (-pad, -pad, pad, pad)).intersects(r): o |= r; mud = True; break
            else: out.append(f.Rect(r))
        rs = out
    return rs

def figuras_uerj(pi, lines, W, H):
    p = d[pi]; zs = []
    for info in p.get_image_info():
        r = f.Rect(info['bbox'])
        if r.width > 20 and r.height > 15 and r.y0 > 40 and r.y1 < H - 35: zs.append(r)
    dr = []
    for g in p.get_drawings():
        r = f.Rect(g['rect'])
        if r.y1 < 45 or r.y0 > H - 40: continue
        if r.x1 < 80: continue  # margem (traço do número da questão)
        if r.width < 0.3 and r.height < 0.3: continue
        if r.height < 2.5 and r.width > 300: continue  # filete
        if r.width > 200 and r.height > 50 and sum(1 for L in lines if r.contains(f.Rect(L['x0'], L['y0'], L['x1'], L['y1']))) >= 3 and not any(r.contains(z) for z in zs): continue  # moldura de texto
        dr.append(r)
    zs += [c for c in une(dr, 5) if c.width > 25 and c.height > 15]
    zs = une(zs, 2)
    zs = [z for z in zs if z.width > 25 and z.height > 15]
    return zs

def figuras_ita(pi, words, W, H):
    import numpy as np
    from scipy import ndimage
    im, _ = _ocr_cache[pi]; K = 300 / 72
    g = np.asarray(im.convert('L')) < 150
    for w in words:
        r = w['r']; g[max(0, int((r.y0 - 1) * K)):int((r.y1 + 1) * K), max(0, int((r.x0 - 1) * K)):int((r.x1 + 1) * K)] = False
    g[:int(40 * K)] = False; g[int((H - 40) * K):] = False
    lab, n = ndimage.label(ndimage.binary_dilation(g, iterations=int(6 * K)))
    zs = []
    for sl in ndimage.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start / K, sl[0].stop / K, sl[1].start / K, sl[1].stop / K
        if x1 - x0 > 45 and y1 - y0 > 28: zs.append(f.Rect(x0 + 4, y0 + 4, x1 - 4, y1 - 4))
    return une(zs, 3)

# ------------------------------------------------------------------ cabeçalhos e seções
SECAO_ITA = re.compile(r'^(F[ÍI]SICA|PORTUGU[ÊE]S|INGL[ÊE]S|MATEM[ÁA]TICA|QU[ÍI]MICA)\s*$')
QITA = re.compile(r'^\s*Quest[ãa]o\s*(\d{1,2})\s*[.:,]?\s*')
ALT_UERJ = re.compile(r'^\s*\(([A-D])\)\s*')
ALT_UFMG = re.compile(r'^\s*([A-D])\)\s*')
QUFMG = re.compile(r'^\s*QUEST[ÃA]O\s+(\d{1,2})\s*$')
FIM_UFMG = [False]

stream = []  # itens: dict(tipo='q', n, pi, y) | dict(tipo='l', pi, L) | dict(tipo='fig', pi, r) | dict(tipo='sec', nome)
for pi in range(P0, len(d)):
    p = d[pi]; W, H = p.rect.width, p.rect.height
    sp = spans_texto(pi) if MODO in ('uerj', 'ufmg') else spans_ocr(pi)
    if MODO == 'ufmg':
        if FIM_UFMG[0]: break
        tudo = ' '.join(s['t'] for s in sp)
        if 'Classifica' in tudo and 'Periódica' in tudo.replace('Peri\u00f3dica', 'Periódica') or 'oi nêgor' in tudo: continue
        body = [s for s in sp if s['r'].y0 >= 28 and s['r'].y1 <= H - 36]
        L = linhas(body)
        if not L or all(re.fullmatch(r'\s*(RASCUNHO|EM BRANCO)\s*', l['text']) for l in L): continue
        ev = []; Lk = []
        for l in L:
            t = l['text'].strip()
            if re.match(r'QUEST(ÃO|ÕES) DISCURSIVA', t.upper()): FIM_UFMG[0] = True; break
            if t.startswith('►'):
                ev.append(dict(tipo='sec', nome=t.lstrip('► ').upper(), pi=pi, y=l['y0'])); continue
            m = QUFMG.match(t)
            if m and l['x0'] < 80:
                ev.append(dict(tipo='q', n=int(m.group(1)), pi=pi, y=l['y0'] - 2, esp=False)); continue
            if re.fullmatch(r'\s*RASCUNHO\s*', t): continue
            Lk.append(l)
        zs = figuras_uerj(pi, Lk, W, H)
        L2 = []
        for l in Lk:
            dentro = [s for s in l['sp'] if any((z + (-2, -2, 2, 2)).contains(s['r']) for z in zs)]
            if len(dentro) == len(l['sp']): continue
            if dentro:
                l = dict(l, sp=[s for s in l['sp'] if s not in dentro]); l['x0'] = min(s['r'].x0 for s in l['sp']); l['x1'] = max(s['r'].x1 for s in l['sp']); l['text'] = junta_txt(l['sp'])
            L2.append(l)
        ev += [dict(tipo='l', pi=pi, L=l, y=l['y0'], mn=[]) for l in L2]
        ev += [dict(tipo='fig', pi=pi, r=z, y=z.y0) for z in zs]
    elif MODO == 'uerj':
        top = ' '.join(s['t'].strip() for s in sp if s['r'].y1 < 45).upper()
        if not top or 'RASCUNHO' in top: continue
        sec = top
        body = [s for s in sp if s['r'].y0 >= 45 and s['r'].y1 <= H - 38]
        heads = [s for s in body if s['size'] >= 25 and re.fullmatch(r'\s*\d{1,2}\s*', s['t'])]
        rot = [s for s in body if s['r'].x1 < 82 and s['t'].strip().lower() == 'questão']
        for h in heads:
            for s in rot:
                if abs(s['r'].y0 - h['r'].y0) < 25: h['r'] = f.Rect(h['r'].x0, min(h['r'].y0, s['r'].y0), h['r'].x1, h['r'].y1)
        body = [s for s in body if s not in heads and s not in rot]
        # números de linha na margem
        mn = [s for s in body if re.fullmatch(r'\s*\d{1,3}\s*', s['t']) and s['size'] <= 9.5 and s['r'].x1 < 60 and int(s['t']) % 5 == 0 and int(s['t']) > 0]
        body = [s for s in body if s not in mn]
        if 'FRANC' in sec: continue
        stream.append(dict(tipo='sec', nome=sec, pi=pi))
        L = linhas(body)
        zs = figuras_uerj(pi, L, W, H)
        # spans dentro de figura = rótulos
        def em_fig(l): return any((z + (-2, -2, 2, 2)).contains(f.Rect(l['x0'], l['y0'], l['x1'], l['y1'])) for z in zs)
        L2 = []
        for l in L:
            dentro = [s for s in l['sp'] if any((z + (-2, -2, 2, 2)).contains(s['r']) for z in zs)]
            if len(dentro) == len(l['sp']): continue
            if dentro:
                l = dict(l, sp=[s for s in l['sp'] if s not in dentro]); l['x0'] = min(s['r'].x0 for s in l['sp']); l['x1'] = max(s['r'].x1 for s in l['sp']); l['text'] = junta_txt(l['sp'])
            L2.append(l)
        ev = [dict(tipo='q', n=int(h['t']), pi=pi, y=h['r'].y0 - 4, esp=('ESPANHOL' in sec)) for h in heads]
        ev += [dict(tipo='l', pi=pi, L=l, y=l['y0'], mn=mn) for l in L2]
        ev += [dict(tipo='fig', pi=pi, r=z, y=z.y0) for z in zs]
    else:
        body = [s for s in sp if s['r'].y0 >= 30 and s['r'].y1 <= H - 30]
        L = linhas(body)
        # rodapé com número de página
        L = [l for l in L if not (re.fullmatch(r'\s*\d{1,2}\s*', l['text']) and l['y0'] > H - 80)]
        ev = []
        for l in L:
            t = l['text'].strip()
            if SECAO_ITA.match(t.upper()) and len(t) < 14: ev.append(dict(tipo='sec', nome=t.upper(), pi=pi, y=l['y0'])); l['skip'] = True; continue
            m = QITA.match(t)
            if m and l['x0'] < 120:
                ev.append(dict(tipo='q', n=int(m.group(1)), pi=pi, y=l['y0'] - 2))
                # tira "Questão N." das palavras da linha
                txt = ''; keep = []
                for s in l['sp']:
                    if len(txt) < m.end() - 1: txt += s['t']; continue
                    keep.append(s)
                if not keep: l['skip'] = True; continue
                l['sp'] = keep; l['x0'] = min(s['r'].x0 for s in keep); l['text'] = junta_txt(keep); l['y0'] += 0.01
        zs = figuras_ita(pi, body, W, H)
        L2 = []
        for l in L:
            if l.get('skip'): continue
            dentro = [s for s in l['sp'] if any((z + (-3, -3, 3, 3)).contains(s['r']) for z in zs)]
            if len(dentro) == len(l['sp']): continue
            if dentro:
                l = dict(l, sp=[s for s in l['sp'] if s not in dentro]); l['x0'] = min(s['r'].x0 for s in l['sp']); l['x1'] = max(s['r'].x1 for s in l['sp']); l['text'] = junta_txt(l['sp'])
            L2.append(l)
        ev += [dict(tipo='l', pi=pi, L=l, y=l['y0'], mn=[]) for l in L2]
        ev += [dict(tipo='fig', pi=pi, r=z, y=z.y0) for z in zs]
    ev.sort(key=lambda e: (e['y'], 0 if e['tipo'] in ('sec', 'q') else 1))
    stream += ev
    print('pág', pi, len(ev), file=sys.stderr)

# ------------------------------------------------------------------ montagem: questões e textos compartilhados
def tem_ultima_alt(itens):
    for it in itens:
        if it['tipo'] != 'l': continue
        t = it['L']['text']
        if MODO == 'uerj' and re.match(r'\s*\(' + LAST + r'\)', t): return True
        if MODO == 'ufmg' and re.match(r'\s*' + LAST + r'\)', t): return True
        if MODO == 'ita' and re.search(r'(?<![A-Za-z])' + LAST + r'\s*\(\s*\)', t): return True
    return False

Q = {}; cur = None; principal = []; local = []; sec = None; buf = []
for e in stream:
    if e['tipo'] == 'sec':
        if e['nome'] != sec:
            if cur is not None and tem_ultima_alt(cur['itens']): cur = None
            sec = e['nome']; principal = []; local = []; buf = []
        continue
    if e['tipo'] == 'q':
        if buf:
            if not principal: principal = buf
            else: local = buf
            buf = []
        n = e['n'] + (50 if (e.get('esp') or (MODO == 'ufmg' and sec and 'ESPANHOLA' in sec)) else 0)
        cur = dict(n=n, pref=principal + local, prefs=[g for g in (principal, local) if g], itens=[], pi=e['pi'], y=e['y'])
        Q[n] = cur
        continue
    if cur is not None and not tem_ultima_alt(cur['itens']):
        cur['itens'].append(e)
    else:
        if cur is not None and tem_ultima_alt(cur['itens']):
            # depois da última alternativa: continuação da última alternativa (mesma página, logo abaixo) ou texto compartilhado
            ult = [i for i in cur['itens'] if i['tipo'] == 'l'][-1]
            if e['tipo'] == 'l' and e['pi'] == ult['pi'] and e['L']['y0'] - ult['L']['y1'] < 6 and e['L']['x0'] > ult['L']['x0'] + 5:
                cur['itens'].append(e); continue
            cur = None
        buf.append(e)

# ------------------------------------------------------------------ WML
def runs_xml(sp, size=21, base=None):
    if base is None: base = statistics.median([s['size'] for s in sp]) if sp else 10
    ly = statistics.median([(s['r'].y0 + s['r'].y1) / 2 for s in sp if s['size'] >= base * 0.9] or [0])
    x = []; last = None
    for s in sp:
        t = s['t']
        if last is not None and s['r'].x0 - last['r'].x1 > 1.8 and not t.startswith(' ') and x and not x[-1][0].endswith(' '): x.append((' ', False, False, None))
        va = None
        if s['size'] < base * 0.82 and MODO == 'uerj':
            cy = (s['r'].y0 + s['r'].y1) / 2
            va = 'superscript' if cy < ly - 1 else ('subscript' if cy > ly + 1 else None)
        x.append((t, s['b'], s['i'], va)); last = s
    out = []
    for t, b, i, va in x:
        t = re.sub(r'[ \t]+', lambda m: ' ' if ' ' in m.group() or len(m.group()) > 1 else '\t', t)
        rp = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>' + ('<w:b/>' if b else '') + ('<w:i/>' if i else '') + (f'<w:vertAlign w:val="{va}"/>' if va else '') + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
        inner = '<w:tab/>'.join(f'<w:t xml:space="preserve">{escape(pp)}</w:t>' for pp in t.split('\t'))
        out.append(f'<w:r><w:rPr>{rp}</w:rPr>{inner}</w:r>')
    return ''.join(out)

KEEP = '<w:keepNext/><w:keepLines/>'
PPR = {
    'p': f'{KEEP}<w:spacing w:after="100"/><w:jc w:val="both"/>',
    'pi': f'{KEEP}<w:spacing w:after="100"/><w:ind w:firstLine="284"/><w:jc w:val="both"/>',
    'v': f'{KEEP}<w:spacing w:after="0"/><w:jc w:val="left"/>',
    'vi': f'{KEEP}<w:spacing w:after="0"/><w:ind w:left="340"/><w:jc w:val="left"/>',
    'ctr': f'{KEEP}<w:spacing w:after="100"/><w:jc w:val="center"/>',
    'ref': f'{KEEP}<w:spacing w:before="40" w:after="140"/><w:jc w:val="right"/>',
    'alt': f'{KEEP}<w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/>',
    'img': f'{KEEP}<w:spacing w:before="60" w:after="80"/><w:jc w:val="center"/>',
    'cmd': f'{KEEP}<w:spacing w:before="120" w:after="120"/><w:jc w:val="both"/>',
}
def P(kind, body): return f'<w:p><w:pPr>{PPR[kind]}</w:pPr>{body}</w:p>'
VAZIO = '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr></w:p>'
NUMPPR = '<w:pPr><w:keepLines/><w:tabs><w:tab w:val="right" w:pos="340"/><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="0" w:line="252" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/></w:pPr>'

def colunas(itens):
    """versos/diálogos em duas colunas lado a lado: a extração por linha mistura as colunas.
    Acha corridas de >= 4 linhas (mesma página) com um vão comum > 18 pt e reordena: coluna esquerda inteira, depois a direita."""
    def gaps(L):
        sp = sorted(L['sp'], key=lambda s: s['r'].x0); g = []
        for a, b in zip(sp, sp[1:]):
            if b['r'].x0 - a['r'].x1 > 18: g.append((a['r'].x1, b['r'].x0))
        return g
    res = []; k = 0
    while k < len(itens):
        it = itens[k]
        if it['tipo'] != 'l' or re.match(r'\s*\([A-E]\)', it['L']['text']):
            res.append(it); k += 1; continue
        g0 = [g for t in itens[k:k + 5] if t['tipo'] == 'l' and t['pi'] == it['pi'] for g in gaps(t['L'])]
        achou = None
        for (ga, gb) in g0:
            x = (ga + gb) / 2; j = k; n = 0
            while j < len(itens) and itens[j]['tipo'] == 'l' and itens[j]['pi'] == it['pi']:
                L = itens[j]['L']
                if re.match(r'\s*\([A-E]\)', L['text']): break
                cs = [(t2['r'].x0 + t2['r'].x1) / 2 for t2 in L['sp']]
                tem = not any(t2['r'].x0 < x - 2 and t2['r'].x1 > x + 2 for t2 in L['sp']) and min(cs) < x < max(cs)
                um_lado = L['x1'] < x + 2 or L['x0'] > x - 2
                if not (tem or um_lado): break
                if tem: n += 1
                j += 1
            if n >= 4: achou = (x, j); break
        if not achou:
            res.append(it); k += 1; continue
        x, j = achou
        # recua as linhas finais só de um lado que já são prosa larga? (fica como está)
        esq, dir_ = [], []
        for t in itens[k:j]:
            L = t['L']
            ls = [s for s in L['sp'] if (s['r'].x0 + s['r'].x1) / 2 < x]; rs = [s for s in L['sp'] if (s['r'].x0 + s['r'].x1) / 2 >= x]
            for lado, sp in ((esq, ls), (dir_, rs)):
                if sp:
                    nl = dict(L, sp=sp, x0=min(s['r'].x0 for s in sp), x1=max(s['r'].x1 for s in sp), text=junta_txt(sp), col=True)
                    lado.append(dict(t, L=nl))
        res += esq + dir_
        k = j
    return res

def bloco_xml(itens, img, fig_n):
    """itens (linhas e figuras) de um trecho contínuo -> WML"""
    itens = colunas(itens)
    out = []
    Ls = [i for i in itens if i['tipo'] == 'l']
    if Ls:
        left = sorted(i['L']['x0'] for i in Ls)[max(0, len(Ls) // 10)]
        right = sorted(i['L']['x1'] for i in Ls)[min(len(Ls) - 1, len(Ls) * 9 // 10)]
        bsize = statistics.median([i['L']['size'] for i in Ls])
    mid = (left + right) / 2 if Ls else 0
    # numeração de linhas (âncoras na margem)
    anchors = {}
    for i in Ls:
        for s in i.get('mn') or []:
            if i['L']['y0'] - 3 <= (s['r'].y0 + s['r'].y1) / 2 <= i['L']['y1'] + 3: anchors[id(i)] = int(s['t'])
    numerar = len(set(anchors.values())) >= 2
    if numerar:
        idx = {}
        pos = {id(i): k for k, i in enumerate(Ls)}
        an = sorted((pos[a], v) for a, v in anchors.items() if a in pos)
        pitch = statistics.median([Ls[k + 1]['L']['y0'] - Ls[k]['L']['y0'] for k in range(len(Ls) - 1) if 0 < Ls[k + 1]['L']['y0'] - Ls[k]['L']['y0'] < 30 and Ls[k]['pi'] == Ls[k + 1]['pi']] or [14])
        bs = Ls[an[0][0]]['L']['size']
        def gap(k): return Ls[k]['L']['y0'] - Ls[k - 1]['L']['y1'] if k > 0 and Ls[k]['pi'] == Ls[k - 1]['pi'] else 0
        # antes da 1ª âncora: conta para trás até o número 1
        k0, v0 = an[0]
        for t in range(v0 - 1, -1, -1):
            k = k0 - (v0 - 1 - t) - 1 + 1
        k = k0; v = v0
        while v >= 1 and k >= 0:
            idx[id(Ls[k])] = v; k -= 1; v -= 1
        # entre âncoras: tira títulos (linha curta depois de salto grande) até a conta fechar
        for (ka, va), (kb, vb) in zip(an, an[1:]):
            seg = list(range(ka + 1, kb))
            extra = len(seg) - (vb - va - 1)
            if extra > 0:
                cand = sorted([k for k in seg if Ls[k]['L']['x1'] < right - 80], key=lambda k: -gap(k))[:extra]
                seg = [k for k in seg if k not in cand]
            for t, k in enumerate(seg): idx[id(Ls[k])] = va + 1 + t
            idx[id(Ls[kb])] = vb
        # depois da última âncora: segue enquanto o texto continua
        kl, vl = an[-1]; k = kl + 1; v = vl + 1
        while k < len(Ls) and abs(Ls[k]['L']['size'] - bs) < 0.8 and gap(k) < pitch * 1.6 and Ls[k]['L']['x0'] < left + 45:
            idx[id(Ls[k])] = v; k += 1; v += 1
        def numero(k): return k
    cur = None  # parágrafo em construção: dict(kind, sp, last)
    meta = []
    def fecha():
        nonlocal cur
        if cur:
            meta.append((cur['kind'], cur.get('nl', 1), cur.get('y0', 0), cur.get('y1', 0)))
            if cur['kind'] == 'num':
                n = cur['num']
                num = f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">{n}</w:t></w:r>' if n % 5 == 0 else ''
                out.append(f'<w:p>{NUMPPR}<w:r><w:tab/></w:r>{num}<w:r><w:tab/></w:r>{runs_xml(cur["sp"], 21, bsize)}</w:p>')
            else:
                sz = 16 if cur['kind'] == 'ref' else 21
                sp = cur['sp']
                if cur['kind'] == 'alt':
                    t0 = sp[0]['t']; m = re.match(r'\s*\(([A-E])\)\s*', t0)
                    if m:
                        sp = [dict(sp[0], t=m.group(1) + ')\t')] + ([dict(sp[0], t=t0[m.end():])] if t0[m.end():].strip() else []) + sp[1:]
                out.append(P(cur['kind'], runs_xml(sp, sz, bsize)))
        cur = None
    prev = None
    for it in itens:
        if it['tipo'] == 'fig':
            fecha()
            if (f.Rect(it['r']) & d[it['pi']].rect).is_empty or it['r'].width < 3 or it['r'].height < 3: continue
            k = f'f{fig_n[0]}'; fig_n[0] += 1
            u, cx, cy = crop(it['pi'], it['r'] + (-3, -3, 3, 3), photo=True)
            img[k] = u; out.append(P('img', f'{{{{IMG:{k}:{cx}:{cy}}}}}')); meta.append(None)
            prev = None; continue
        L = it['L']; t = L['text']
        if numerar and id(it) in idx:
            fecha(); cur = dict(kind='num', sp=L['sp'], num=idx[id(it)]); fecha(); prev = L; continue
        is_alt = bool(ALT_UERJ.match(t)) if MODO == 'uerj' else bool(ALT_UFMG.match(t)) if MODO == 'ufmg' else False
        curto = L['x1'] < right - 30
        if L['size'] <= bsize - 2.5 and L['x0'] > left + (right - left) * 0.25: kind = 'ref'
        elif abs((L['x0'] + L['x1']) / 2 - mid) < 18 and L['x0'] > left + 25 and curto: kind = 'ctr'
        elif is_alt: kind = 'alt'
        else: kind = 'p'
        novo = True
        if cur and prev is not None and it['pi'] == it.get('pi') and kind == cur['kind'] and kind in ('p', 'ref', 'alt') and not is_alt:
            gap = L['y0'] - prev['y1']
            pt = prev['text'].rstrip(); nt = L['text'].lstrip()
            cheia = prev['x1'] >= right - 30 and gap < (prev['y1'] - prev['y0']) * 0.75 and L['x0'] <= left + 12
            if cheia and (pt.endswith('-') or (nt[:1].islower()) or nt[:1] in '(,;:–—"“0123456789' or not re.search(r'[.!?:;,”"]$', pt)): novo = False
            elif cheia and re.search(r'[.!?”"]$', pt) and kind == 'p' and abs(L['size'] - prev['size']) < 0.5 and MODO == 'uerj' and L['font'] if False else False: novo = False
            if kind == 'alt' and gap < 8: novo = False
            if kind == 'ref' and gap < 6: novo = False
        if cur and cur['kind'] == 'alt' and not is_alt and prev is not None and L['y0'] - prev['y1'] < 8 and L['x0'] > left + 8 and kind != 'ref': novo = False; kind = 'alt'
        if novo:
            fecha()
            if kind == 'p' and curto and prev is not None and prev['x1'] < right - 30 and L['y0'] - prev['y1'] > (prev['y1'] - prev['y0']) * 0.9 and out and 'w:val="left"' in out[-1]:
                out.append(VAZIO); meta.append(None)  # estrofe
            if kind == 'p' and L['x0'] > left + 8 and L['x0'] < left + 40: kind = 'pi'
            cur = dict(kind=kind, sp=list(L['sp']), nl=1, y0=L['y0'], y1=L['y1'])
        else:
            if cur['sp'][-1]['t'].rstrip().endswith('-') and L['text'][:1].islower():
                cur['sp'][-1] = dict(cur['sp'][-1], t=cur['sp'][-1]['t'].rstrip()[:-1])
                cur['sp'] += list(L['sp'])
            else:
                cur['sp'] += [dict(L['sp'][0], t=' ')] + list(L['sp']) if not cur['sp'][-1]['t'].endswith(' ') else list(L['sp'])
            cur['nl'] = cur.get('nl', 1) + 1; cur['y1'] = L['y1']
            if cur['sp'] and len(cur['sp']) > len(L['sp']):
                # hífen de translineação
                pass
        prev = L
    fecha()
    # versos: parágrafos de uma linha ('p'/'pi') em sequência (>= 3) viram versos ('v'); salto maior entre eles = estrofe
    res = []; k = 0
    while k < len(out):
        j = k
        while j < len(out) and meta[j] and meta[j][0] in ('p', 'pi') and meta[j][1] == 1: j += 1
        if j - k >= 3:
            gaps = [meta[t + 1][2] - meta[t][3] for t in range(k, j - 1)]
            g0 = sorted(gaps)[len(gaps) // 2] if gaps else 0
            for t in range(k, j):
                res.append(out[t].replace(PPR[meta[t][0]], PPR['v'], 1))
                if t < j - 1 and gaps[t - k] > g0 + 6: res.append(VAZIO)
            k = j
        else:
            res.append(out[k]); k += 1
    return res

def verso_fix(parts):
    """parágrafos de uma linha curta em sequência (>=2) viram versos (alinhados à esquerda, sem espaço)"""
    return parts

out = {}
for n in sorted(Q):
    q = Q[n]; img = {}; fig_n = [0]
    parts = []
    # prefixo (texto compartilhado) e corpo
    for grupo in q['prefs'] + [q['itens']]:
        parts += bloco_xml(grupo, img, fig_n)
    x = ''.join(parts)
    reg = {}; k = 0
    for grupo in ([q['pref']] if q['pref'] else []) + [q['itens']]:
        porpag = {}
        for it in grupo:
            r = f.Rect(it['L']['x0'], it['L']['y0'], it['L']['x1'], it['L']['y1']) if it['tipo'] == 'l' else f.Rect(it['r'])
            for s in (it.get('mn') or []) if it['tipo'] == 'l' else []:
                pass
            porpag.setdefault(it['pi'], f.Rect(r)); porpag[it['pi']] |= r
        if grupo is q['itens']: porpag.setdefault(q['pi'], f.Rect(40, q['y'], 60, q['y'] + 10)); porpag[q['pi']] |= f.Rect(30, q['y'], 60, q['y'] + 10)
        for pi in sorted(porpag):
            r = porpag[pi]; reg[f'{pi}|{k}'] = [max(0, r.x0 - 4), r.y0 - 3, r.x1 + 4, r.y1 + 3]; k += 1
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x)).strip()
    out[str(n)] = dict(x=x, img=img, txt=txt, flags=(['texto-compartilhado'] if q['pref'] else []), reg=reg)
json.dump(out, open(OUT, 'w'), ensure_ascii=False)
print(OUT, len(out), sorted(map(int, out)))
