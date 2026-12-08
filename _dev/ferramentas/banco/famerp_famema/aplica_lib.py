import re
"""Aplica as revisões (rev/res/res_*.json) sobre a extração automática e gera work/final_<ano>.json.
Bloco de figura nova: ["fig", ["R1", largura_pt]] + "recortes": {"R1": [x0, y0, x1, y1]} em pixels de orig/<id>.jpg (150 dpi)."""
import json, glob, sys, io, base64, re
sys.path.insert(0, '/home/claude/fam/rev/lib')
import mathx, pymupdf as f
from PIL import Image
ANOS = ['R2020', 'R2021', 'R2022', 'R2023', 'R2024', 'R2025', 'R2026', 'M2020', 'M2021', 'M2022', 'M2023', 'M2024', 'M2025', 'M2026', 'M2027']
PDF = {'R2020': 'famerp2020_1dia_prova', 'R2021': 'famerp2021_1dia_prova', 'R2022': 'famerp2022_1dia_prova', 'R2023': 'famerp2023_1dia_prova', 'R2024': 'famerp2024_1dia_prova', 'R2025': 'famerp2025_1dia_prova', 'R2026': 'famerp2026_1dia_prova', 'M2020': 'famema2020', 'M2021': 'famema2021', 'M2022': 'famema2022_obj', 'M2023': 'famema2023', 'M2024': 'famema2024', 'M2025': 'famema2025', 'M2026': 'famema2026', 'M2027': 'famema2027'}
def ano_de(qid): return qid.split('_')[0]
def stack(d, reg):
    out = []; y = 0
    for k, r in sorted(reg.items(), key=lambda a: (int(a[0].split('|')[0]), a[0].split('|')[1])):
        pi = int(k.split('|')[0]); Rr = f.Rect(r) + (-6, -4, 6, 4)
        h = int(round(Rr.height * 150 / 72)); out.append((pi, Rr, y, h)); y += h + 12
    return out
def crop_px(d, st, box):
    x0, y0, x1, y1 = box
    for pi, Rr, yo, h in st:
        if yo - 2 <= y0 <= yo + h + 2:
            k = 72 / 150
            r = f.Rect(Rr.x0 + x0 * k, Rr.y0 + (y0 - yo) * k, Rr.x0 + x1 * k, Rr.y0 + (y1 - yo) * k)
            pm = d[pi].get_pixmap(clip=r, dpi=300); im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
            b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
            return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), im.size
    raise ValueError('recorte fora da questão')
def size(u):
    im = Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))); return im.size

def _rs(c):
    if isinstance(c, str): return re.sub(r'(?<!\\)R\$(?=\s?\d)', r'R\\$', c.replace('{,}', ','))
    if isinstance(c, list): return [_rs(z) for z in c]
    return c

def norm_blocks(blocos):
    out = []
    for t, c in blocos:
        c = _rs(c)
        if t == 'fig': c = tuple(c)
        elif t == 'tbl' and isinstance(c, list) and len(c) == 2 and isinstance(c[0], list) and c[0] and isinstance(c[0][0], list) and all(isinstance(w, (int, float)) for w in c[1]): c = (c[0], c[1])
        elif t == 'altimgs': c = [tuple(z) for z in c]
        out.append((t, c))
    return out


def auto_parts(x):
    """Divide o WML automático em elementos de topo (w:p e w:tbl)."""
    parts = []; i = 0
    while i < len(x):
        if x.startswith('<w:tbl>', i):
            j = x.index('</w:tbl>', i) + 8
        elif x.startswith('<w:p>', i) or x.startswith('<w:p ', i):
            j = x.index('</w:p>', i) + 6
        else:
            j = x.find('<w:', i + 1); j = len(x) if j < 0 else j
        parts.append(x[i:j]); i = j
    return parts

def part_text(p):
    import re
    t = re.sub(r'<w:tab/>', '\t', p); t = re.sub(r'\{\{IMG:([^:}]+):[^}]+\}\}', r'[figura \1]', t)
    return re.sub(r'<[^>]+>', '', t).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')

def aplica_estilos(x, subs, estilos):
    from xml.sax.saxutils import escape
    for a, b in subs or []:
        ea, eb = escape(a), escape(b)
        if ea not in x: raise ValueError('troca não encontrada: ' + a)
        x = x.replace(ea, eb)
    for trecho, st in estilos or []:
        et = escape(trecho); found = False
        def f(m):
            nonlocal found
            rpr, txt = m.group(1), m.group(2)
            if et not in txt or found: return m.group(0)
            if st.startswith('n') and {'i': '<w:i/>', 'b': '<w:b/>', 'u': '<w:u w:val="single"/>'}[st[1]] not in rpr: return m.group(0)
            if not st.startswith('n') and {'i': '<w:i/>', 'b': '<w:b/>', 'u': '<w:u w:val="single"/>'}[st] in rpr: return m.group(0)
            found = True
            k = txt.index(et); pre, mid, pos = txt[:k], et, txt[k + len(et):]
            TG = {'i': '<w:i/>', 'b': '<w:b/>', 'u': '<w:u w:val="single"/>'}
            if st.startswith('n'):
                r2 = rpr.replace(TG[st[1]], '')
            else:
                tag = TG[st]; r2 = rpr.replace('</w:rPr>', tag + '</w:rPr>') if tag not in rpr else rpr
            o = ''
            if pre: o += f'<w:r>{rpr}<w:t xml:space="preserve">{pre}</w:t></w:r>'
            o += f'<w:r>{r2}<w:t xml:space="preserve">{mid}</w:t></w:r>'
            if pos: o += f'<w:r>{rpr}<w:t xml:space="preserve">{pos}</w:t></w:r>'
            return o
        import re
        x = re.sub(r'<w:r>(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)<w:t xml:space="preserve">([^<]*)</w:t></w:r>', f, x)  # rPr não pode atravessar runs (bug: duplicava "D)\t")
        if not found: raise ValueError('trecho para estilo não encontrado: ' + trecho)
    return x

import re
def monta(qa, r, d):
    """Monta a questão revisada: blocos (com ["auto",[i,j]] para reaproveitar trechos da extração automática), trocas e estilos."""
    import mathx
    st = stack(d, qa['reg'])
    figs = {k: (u, size(u)) for k, u in qa['img'].items()}
    for k, box in (r.get('recortes') or {}).items(): figs[k] = crop_px(d, st, box)
    for k, (outro, box) in (r.get('recortes_ext') or {}).items():
        import json as _j
        ano2, n2 = ano_de(outro), str(int(outro.split('_')[1]))
        Q2 = _j.load(open(f'/home/claude/fam/work/q{ano2}.json'))
        figs[k] = crop_px(d, stack(d, Q2[n2]['reg']), box)
    for k, (pg, x0, y0, x1, y1) in (r.get('recortes_pag') or {}).items():  # recorte direto da página (pontos do PDF)
        pm = d[pg].get_pixmap(clip=f.Rect(x0, y0, x1, y1), dpi=300); im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        b_ = io.BytesIO(); im.save(b_, 'PNG', optimize=True); figs[k] = ('data:image/png;base64,' + base64.b64encode(b_.getvalue()).decode(), im.size)
    parts = auto_parts(qa['x'])
    if r.get('blocos'):
        xs = []; seq = []
        for t, c in r['blocos']:
            if t == 'autoext':  # ["autoext", ["C2025_18", i, j]] trecho automático de OUTRA questão (texto comum)
                import json as _j
                if seq: xs.append(mathx.build(norm_blocks(seq), figs)); seq = []
                o2 = c[0]; Q2 = _j.load(open(f'/home/claude/fam/work/q{ano_de(o2)}.json'))[str(int(o2.split('_')[1]))]
                seg = ''.join(auto_parts(Q2['x'])[c[1]:c[2] + 1])
                if 'pl' in c[3:]: seg = re.sub(r'<w:spacing w:after="\d+"/>(?:<w:ind w:firstLine="\d+"/>)?<w:jc w:val="(both|center)"/>', r'<w:spacing w:after="0"/><w:jc w:val="\1"/>', seg)
                xs.append(seg); continue
            if t == 'auto':
                if seq: xs.append(mathx.build(norm_blocks(seq), figs)); seq = []
                i0, i1 = c[0], c[1]; seg = ''.join(parts[i0:i1 + 1])
                for st in (c[2:] if len(c) > 2 else []):
                    if st == 'pl':
                        seg = re.sub(r'<w:spacing w:after="\d+"/>(?:<w:ind w:firstLine="\d+"/>)?<w:jc w:val="(?:both|center)"/>', '<w:spacing w:after="0"/><w:jc w:val="left"/>', seg); continue
                    tag = {'i': '<w:i/>', 'b': '<w:b/>', 'u': '<w:u w:val="single"/>'}[st]
                    seg = re.sub(r'<w:r><w:rPr>(.*?)</w:rPr>', lambda m: '<w:r><w:rPr>' + (m.group(1) if tag in m.group(1) else m.group(1).replace('<w:sz ', tag + '<w:sz ', 1) if '<w:sz ' in m.group(1) else m.group(1) + tag) + '</w:rPr>', seg)
                xs.append(seg)
            else: seq.append([t, c])
        if seq: xs.append(mathx.build(norm_blocks(seq), figs))
        x = ''.join(xs)
    else:
        x = qa['x']
    for a, b in r.get('quebras') or []: x = quebra(x, a, b)
    for tr in r.get('vazio_apos') or []: x = vazio_apos(x, tr)
    for tr, al in r.get('paralin') or []: x = paralin(x, tr, al)
    for fim in r.get('junta') or []: x = junta_p(x, fim)
    if r.get('cores_tabela'):  # fundo da 1ª célula de cada linha (a partir da 2ª) da última tabela: legendas por cor
        tbs = list(re.finditer(r'<w:tbl>.*?</w:tbl>', x)); m = tbs[-1]; tb = m.group(0); cores = list(r['cores_tabela'])
        def _tr(mm):
            if not cores: return mm.group(0)
            c = cores.pop(0)
            return mm.group(0).replace('<w:tcPr>', '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % c, 1)
        trs = re.findall(r'<w:tr>.*?</w:tr>', tb)
        tb2 = tb[:tb.find(trs[0])] + trs[0] + ''.join(re.sub(r'^<w:tr>.*?<w:tc>.*?</w:tc>', _tr, t) for t in trs[1:]) + tb[tb.rfind('</w:tr>') + 7:]
        x = x[:m.start()] + tb2 + x[m.end():]
    if r.get('centraliza_tabela'):
        x = re.sub(r'<w:tbl>.*?</w:tbl>', lambda m: re.sub(r'<w:jc w:val="(?:left|both)"/>', '<w:jc w:val="center"/>', re.sub(r'<w:ind w:firstLine="\d+"/>', '', m.group(0))), x, count=1)
    x = aplica_estilos(x, r.get('trocas'), r.get('estilos'))
    usados = set(re.findall(r'\{\{IMG:([^:}]+):', x))
    return x, {k: figs[k][0] for k in usados}


RUNRE = re.compile(r'<w:r>(<w:rPr>.*?</w:rPr>)?((?:<w:t[^>]*>[^<]*</w:t>|<w:tab/>)*)</w:r>')
def quebra(x, antes, depois):
    """Divide em dois o parágrafo em que o texto 'antes' é seguido (com espaço) por 'depois'."""
    from xml.sax.saxutils import escape, unescape
    for pm in re.finditer(r'<w:p>(<w:pPr>.*?</w:pPr>)(.*?)</w:p>', x):
        ppr, body = pm.group(1), pm.group(2)
        runs = [(m.group(1) or '', m.group(2), m.start(), m.end()) for m in RUNRE.finditer(body)]
        txts = [unescape(re.sub(r'</?w:t(?:\s[^>]*)?>', '', re.sub(r'<w:tab/>', '\t', r[1]))) for r in runs]
        full = ''.join(txts)
        k = full.find(antes)
        if k < 0: continue
        j = k + len(antes); rest = full[j:]
        if not rest.lstrip().startswith(depois): continue
        cut0 = j; cut1 = j + (len(rest) - len(rest.lstrip()))
        # monta os dois parágrafos
        def piece(a, b):
            out = []; pos = 0
            for (rpr, _, _, _), t in zip(runs, txts):
                s0, s1 = max(a, pos), min(b, pos + len(t))
                if s0 < s1:
                    out.append(f'<w:r>{rpr}' + '<w:tab/>'.join(f'<w:t xml:space="preserve">{escape(z)}</w:t>' for z in t[s0 - pos:s1 - pos].split('\t')) + '</w:r>')
                pos += len(t)
            return ''.join(out)
        p1 = f'<w:p>{ppr}{piece(0, cut0)}</w:p>'; p2 = f'<w:p>{ppr}' + ('<w:r><w:tab/></w:r>' if 'w:hanging=' in ppr and not full[cut1:].startswith('\t') else '') + f'{piece(cut1, len(full))}</w:p>'
        return x[:pm.start()] + p1 + p2 + x[pm.end():]
    raise ValueError('quebra não encontrada: ' + antes[:40])


def _ptxt(p):
    from xml.sax.saxutils import unescape
    return unescape(re.sub(r'<[^>]+>', '', p))
def vazio_apos(x, trecho):
    """Insere uma linha em branco (separação de estrofes) depois do parágrafo que contém 'trecho'."""
    nth = 1
    if isinstance(trecho, list): trecho, nth = trecho
    for m in re.finditer(r'<w:p>.*?</w:p>', x):
        if trecho in _ptxt(m.group(0)):
            nth -= 1
            if nth: continue
            return x[:m.end()] + '<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="0"/></w:pPr></w:p>' + x[m.end():]
    raise ValueError('vazio_apos não achou: ' + trecho[:40])
def paralin(x, trecho, al):
    """Muda o alinhamento do parágrafo que contém 'trecho': 'ref' (à direita, menor), 'ctr' (centralizado, sem espaço depois), 'left'."""
    for m in re.finditer(r'<w:p>(<w:pPr>.*?</w:pPr>)?(.*?)</w:p>', x):
        p = m.group(0)
        if trecho not in _ptxt(p): continue
        corpo = m.group(2)
        if al == 'ref':
            ppr = '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="40" w:after="140"/><w:jc w:val="right"/></w:pPr>'
            corpo = re.sub(r'<w:sz w:val="\d+"/><w:szCs w:val="\d+"/>', '<w:sz w:val="17"/><w:szCs w:val="17"/>', corpo)
        elif al == 'ctr': ppr = '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="0"/><w:jc w:val="center"/></w:pPr>'
        else: ppr = '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="0"/><w:jc w:val="left"/></w:pPr>'
        return x[:m.start()] + '<w:p>' + ppr + corpo + '</w:p>' + x[m.end():]
    raise ValueError('paralin não achou: ' + trecho[:40])

def junta_p(x, fim):
    """Junta ao seguinte o parágrafo cujo texto termina com 'fim' (verso partido na extração)."""
    for m in re.finditer(r'<w:p>(?:(?!</w:p>).)*</w:p>', x):
        if _ptxt(m.group(0)).rstrip().endswith(fim):
            n = re.match(r'<w:p>(?:<w:pPr>(?:(?!</w:pPr>).)*</w:pPr>)?', x[m.end():])
            sp = '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr><w:t xml:space="preserve"> </w:t></w:r>'
            return x[:m.end() - 6] + sp + x[m.end() + n.end():]
    raise ValueError('junta não achou: ' + fim[:40])
