"""Aplica as revisões (rev/res/res_*.json) sobre a extração automática e gera work/final_<ano>.json.
Bloco de figura nova: ["fig", ["R1", largura_pt]] + "recortes": {"R1": [x0, y0, x1, y1]} em pixels de orig/<id>.jpg (150 dpi)."""
import json, glob, sys, io, base64, re
sys.path.insert(0, '/home/claude/en2/rev/lib')
import mathx, pymupdf as f
from aplica_lib import norm_blocks, monta, PDF, ano_de
from PIL import Image
R = {}
for fn in sorted(glob.glob('rev/res/res_*.json')) + sorted(glob.glob('rev/res2/res_*.json')):
    for k, v in json.load(open(fn)).items():
        if v != 'ok' or k not in R: R[k] = v
# patch do coordenador: junta operações (quebras/estilos/trocas/recortes) ou substitui blocos
import os
if os.path.exists('rev/patch.json'):
    for k, v in json.load(open('rev/patch.json')).items():
        base = R.get(k); base = {} if base in (None, 'ok') else dict(base)
        for kk, vv in v.items():
            if kk in ('quebras', 'estilos', 'trocas'): base[kk] = (base.get(kk) or []) + vv
            elif kk in ('recortes', 'recortes_ext', 'recortes_pag'): base[kk] = {**(base.get(kk) or {}), **vv}
            else: base[kk] = vv
        R[k] = base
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
out = {}; erros = []; nman = 0
for ano in PDF:
    Q = json.load(open(f'work/q{ano}.json')); d = f.open(f'pdf/{PDF[ano]}.pdf')
    for n, v in Q.items():
        qid = f'{ano}_{int(n):02d}'; r = R.get(qid)
        try:
            if r is None or r == 'ok':
                out[qid] = dict(x=v['x'], img=v['img'], manual=False, rev=r is not None)
            else:
                x, imgs = monta(v, r, d)
                out[qid] = dict(x=x, img=imgs, manual=True, rev=True); nman += 1
        except Exception as e:
            erros.append((qid, repr(e)[:300])); out[qid] = dict(x=v['x'], img=v['img'], manual=False, rev=False, erro=repr(e)[:300])
import re as _re
def frac_gap(x):  # alternativas com fração: espaço entre elas para os termos não encostarem
    return _re.sub(r'(<w:p><w:pPr><w:keepNext/><w:keepLines/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after=")0("/>.*?</w:p>)', lambda m: m.group(1) + ('120' if '<m:f>' in m.group(2) or '<m:f ' in m.group(2) else '0') + m.group(2), x)
def sem_espaco_ponto(x):  # "Leia o texto ." -> "Leia o texto." (só no 1º parágrafo, a frase de apresentação)
    i = x.find('</w:p>')
    if i < 0: return x
    p0 = x[:i]
    p0 = _re.sub(r'<w:r><w:rPr>(?:(?!</w:rPr>).)*</w:rPr><w:t xml:space="preserve"> </w:t></w:r>(?=<w:r><w:rPr>(?:(?!</w:rPr>).)*</w:rPr><w:t xml:space="preserve">[.,;:])', '', p0)
    p0 = _re.sub(r' </w:t></w:r>(?=<w:r><w:rPr>(?:(?!</w:rPr>).)*</w:rPr><w:t xml:space="preserve">[.,;:])', '</w:t></w:r>', p0)
    return p0 + x[i:]
def nota_sobrescrito(x):  # notas de rodapé dos textos ("1 cacimbo: ..."): número sobrescrito
    def f(m):
        rpr = m.group(2)
        if 'vertAlign' in rpr: return m.group(0)
        return m.group(1) + rpr.replace('<w:sz ', '<w:vertAlign w:val="superscript"/><w:sz ', 1) + m.group(3)
    return _re.sub(r'(</w:pPr><w:r><w:rPr>)((?:(?!</w:rPr>).)*<w:sz w:val="1[78]"/>(?:(?!</w:rPr>).)*)(</w:rPr><w:t xml:space="preserve">\d{1,2}</w:t></w:r>)(?=<w:r>)', f, x)
for k in out: out[k]['x'] = nota_sobrescrito(sem_espaco_ponto(frac_gap(out[k]['x'])))
# ligaduras tipográficas do PDF -> letras
LIG = {'\ufb00': 'ff', '\ufb01': 'fi', '\ufb02': 'fl', '\ufb03': 'ffi', '\ufb04': 'ffl'}
for k in out:
    for a_, b_ in LIG.items(): out[k]['x'] = out[k]['x'].replace(a_, b_)
# instrução da parte de Física da prova (vale para um intervalo de questões): entra no início de cada questão do intervalo, sem citar números
INSTR = {}  # (UNICAMP) instrução da parte de Física por intervalo
JA = _re.compile(r'(?i)aproxime|sempre que necess|valores aproximados')
for k in out:
    a_, n_ = k[1:5], int(k.split('_')[1])
    if a_ in INSTR and INSTR[a_][0] <= n_ <= INSTR[a_][1]:
        txt = _re.sub(r'<[^>]+>', '', out[k]['x'])
        if JA.search(txt[:400]): continue
        out[k]['x'] = mathx.build(norm_blocks([['p', INSTR[a_][2]]]), {}) + out[k]['x']
# versos com alinhamento misto (centralizados/recuados na extração): todos à esquerda, sem espaço depois
VERSOS = []
VERSOS_DEGRAU = []
def versos(x, degrau=False):
    ps = _re.findall(r'<w:p>.*?</w:p>|<w:tbl>.*?</w:tbl>', x)
    out = []; fim = False
    for i, p in enumerate(ps):
        if i == 0 or fim or p.startswith('<w:tbl>'): out.append(p); continue
        if 'w:val="right"' in p.split('</w:pPr>')[0]: fim = True; out.append(p); continue
        t = _re.sub(r'<[^>]+>', '', p)
        if len(t) > 95 or '{{IMG' in p: out.append(p); continue
        ppr = _re.search(r'<w:pPr>(.*?)</w:pPr>', p)
        old = ppr.group(1) if ppr else ''
        ind = '<w:ind w:left="567"/>' if degrau and 'w:val="center"' in old else ''
        new = ('<w:keepNext/>' if '<w:keepNext/>' in old else '') + '<w:keepLines/><w:spacing w:after="0"/>' + ind + '<w:jc w:val="left"/>'
        out.append(p.replace('<w:pPr>' + old + '</w:pPr>', '<w:pPr>' + new + '</w:pPr>', 1) if ppr else p)
    return ''.join(out) if ''.join(ps) == x else x
for k in VERSOS:
    if k in out: out[k]['x'] = versos(out[k]['x'])
for k in VERSOS_DEGRAU:
    if k in out: out[k]['x'] = versos(out[k]['x'], True)
# parágrafos de prosa que saíram centralizados na extração -> justificados com recuo
def prosa(x, trecho):
    def f(m):
        p = m.group(0)
        if trecho not in _re.sub(r'<[^>]+>', '', p): return p
        return _re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="100"/><w:ind w:firstLine="284"/><w:jc w:val="both"/></w:pPr>', p, count=1)
    return _re.sub(r'<w:p>.*?</w:p>', f, x)
# parágrafo partido em dois na extração -> junta com o seguinte
def junta(x, fim):
    ps = _re.findall(r'<w:p>.*?</w:p>|<w:tbl>.*?</w:tbl>', x)
    if ''.join(ps) != x: return x
    for i, pp in enumerate(ps[:-1]):
        if _re.sub(r'<[^>]+>', '', pp).rstrip().endswith(fim):
            corpo = _re.sub(r'^<w:p>(?:<w:pPr>.*?</w:pPr>)?', '', ps[i + 1])[:-6]
            sp = '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr><w:t xml:space="preserve"> </w:t></w:r>'
            ps[i] = pp[:-6] + sp + corpo + '</w:p>'; del ps[i + 1]
            return ''.join(ps)
    raise ValueError('junta não achou: ' + fim)
# Passaredo (U2022_61): versos em duas colunas, copiados do PDF, numa tabela sem bordas
def duas_colunas(k, pi, y0, y1, xmeio):
    dd = f.open(f'pdf/{PDF[ano_de(k)]}.pdf'); E = []; D = []
    for bl in dd[pi].get_text('dict')['blocks']:
        for l in bl.get('lines', []):
            r = f.Rect(l['bbox'])
            if y0 <= r.y0 and r.y1 <= y1 and r.x0 > 310:
                (E if r.x0 < xmeio else D).append((round(r.y0), ''.join(sp['text'] for sp in l['spans']).strip()))
    E.sort(); D.sort(); dy = {y: t for y, t in D}
    rp = '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'
    cel = lambda t: f'<w:tc><w:tcPr><w:tcW w:w="3000" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="left"/></w:pPr>' + (f'<w:r>{rp}<w:t xml:space="preserve">{t}</w:t></w:r>' if t else '') + '</w:p></w:tc>'
    rows = ''.join('<w:tr>' + cel(t) + cel(dy.get(y, '')) + '</w:tr>' for y, t in E)
    return '<w:tbl><w:tblPr><w:tblW w:w="6000" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders></w:tblPr><w:tblGrid><w:gridCol w:w="3000"/><w:gridCol w:w="3000"/></w:tblGrid>' + rows + '</w:tbl>'
# cabeçalho de tabela com células mescladas: célula com texto seguida de células vazias -> gridSpan
def mescla_cab(x):
    m = _re.search(r'<w:tbl>.*?</w:tbl>', x)
    if not m: return x
    tb = m.group(0); tr = _re.search(r'<w:tr>.*?</w:tr>', tb).group(0)
    tcs = _re.findall(r'<w:tc>.*?</w:tc>', tr); novo = []; i = 0
    while i < len(tcs):
        tc = tcs[i]; j = i + 1
        if _re.sub(r'<[^>]+>', '', tc).strip():
            while j < len(tcs) and not _re.sub(r'<[^>]+>', '', tcs[j]).strip(): j += 1
        span = j - i
        if span > 1:
            w = sum(int(_re.search(r'<w:tcW w:w="(\d+)"', t).group(1)) for t in tcs[i:j])
            tc = _re.sub(r'<w:tcW w:w="\d+" w:type="dxa"/>', f'<w:tcW w:w="{w}" w:type="dxa"/><w:gridSpan w:val="{span}"/>', tc, 1)
        novo.append(tc); i = j
    tr2 = tr.replace(''.join(tcs), ''.join(novo))
    return x.replace(tr, tr2, 1)
for k in []: out[k]['x'] = mescla_cab(out[k]['x'])
# duas figuras consecutivas que ficam lado a lado no original
def lado_a_lado(x):
    m = _re.search(r'<w:p><w:pPr>(?:(?!</w:pPr>).)*</w:pPr>(\{\{IMG:[^}]+\}\})</w:p><w:p><w:pPr>(?:(?!</w:pPr>).)*</w:pPr>(\{\{IMG:[^}]+\}\})</w:p>', x)
    if not m: return x
    nb = '<w:tblBorders>' + ''.join(f'<w:{e} w:val="nil"/>' for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')) + '</w:tblBorders>'
    cel = lambda im: f'<w:tc><w:tcPr><w:tcW w:w="4800" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="center"/></w:pPr>{im}</w:p></w:tc>'
    tb = f'<w:tbl><w:tblPr><w:tblW w:w="9600" w:type="dxa"/><w:jc w:val="center"/>{nb}</w:tblPr><w:tblGrid><w:gridCol w:w="4800"/><w:gridCol w:w="4800"/></w:tblGrid><w:tr>' + cel(m.group(1)) + cel(m.group(2)) + '</w:tr></w:tbl>'
    return x[:m.start()] + tb + x[m.end():]
for k in []: out[k]['x'] = lado_a_lado(out[k]['x'])
# alternativas formadas por versos: um verso por linha, texto copiado do PDF
alt_wml = None
for k in []:
    ano = ano_de(k); n = str(int(k.split('_')[1]))
    qa = json.load(open(f'work/q{ano}.json'))[n]; dd = f.open(f'pdf/{PDF[ano]}.pdf')
    x = out[k]['x']; ps = _re.findall(r'<w:p>.*?</w:p>|<w:tbl>.*?</w:tbl>', x)
    ia = next(i for i, pp in enumerate(ps) if _re.sub(r'<[^>]+>', '', pp).lstrip().startswith('A)'))
    if ia > 0 and not _re.sub(r'<[^>]+>', '', ps[ia - 1]).strip() and '{{IMG' not in ps[ia - 1]: ia -= 1
    out[k]['x'] = ''.join(ps[:ia]) + alt_wml(dd, qa['reg'])
# endereços eletrônicos: espaço dentro do endereço (quebra de linha da prova) sai; "jpeg .Acessado" -> "jpeg. Acessado"
from xml.sax.saxutils import escape as _esc, unescape as _unesc
_RUN = _re.compile(r'(<w:t xml:space="preserve">)([^<]*)(</w:t>)')
URLRE = _re.compile(r'(?:https?://|www\.)[^\s()]*(?:\s+(?=[^\s()]*[/\-_=&?][^\s()]*)(?![A-ZÁÉ][a-z])[^\s()]+)*')
def url_fix(x):
    def para(pm):
        p = pm.group(0); ms = list(_RUN.finditer(p))
        if not ms: return p
        txt = [_unesc(m.group(2)) for m in ms]; full = ''.join(txt)
        dele = set(); ins = {}
        for u in URLRE.finditer(full):
            seg = u.group(0)
            for i, ch in enumerate(seg):
                if ch.isspace(): dele.add(u.start() + i)
            e = u.end()
            m2 = _re.match(r' \.(?=[A-Z])', full[e:])
            if m2: dele.add(e); ins[e + 1] = ' '
        if not dele: return p
        out = []; pos = 0; last = 0
        for m, t in zip(ms, txt):
            nt = ''.join((ch if pos + i not in dele else '') + ins.get(pos + i, '') for i, ch in enumerate(t)); pos += len(t)
            out.append(p[last:m.start()] + m.group(1) + _esc(nt) + m.group(3)); last = m.end()
        return ''.join(out) + p[last:]
    return _re.sub(r'<w:p>.*?</w:p>', para, x)
for k in out: out[k]['x'] = url_fix(out[k]['x'])
# texto comum que a extração não repetiu na questão seguinte: copia os elementos já revisados da questão-base
PREFIXO = {}
for k, (b_, i0, i1) in PREFIXO.items():
    ps = _re.findall(r'<w:p>.*?</w:p>|<w:tbl>.*?</w:tbl>', out[b_]['x'])
    seg = ''.join(ps[i0:i1 + 1]); out[k]['x'] = seg + out[k]['x']
    for im in _re.findall(r'\{\{IMG:([^:}]+):', seg): out[k]['img'][im] = out[b_]['img'][im]
# linha em branco entre o comando e a alternativa A (padrão UFU), também nas questões remontadas em blocos
VAZIO = '<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr></w:p>'
def branco_antes_alt(x):
    ps = _re.findall(r'<w:p>.*?</w:p>|<w:tbl>.*?</w:tbl>', x)
    if ''.join(ps) != x: return x
    for i, pp in enumerate(ps):
        if _re.match(r'A\)', _re.sub(r'<w:tab/>', ' ', _re.sub(r'<(?!w:tab/)[^>]+>', '', pp)).strip()) and i and not pp.startswith('<w:tbl>'):
            ant = ps[i - 1]
            if '{{IMG' in ant or _re.sub(r'<[^>]+>', '', ant).strip(): ps.insert(i, VAZIO)
            break
    return ''.join(ps)
for k in out: out[k]['x'] = branco_antes_alt(out[k]['x'])
# colchete que na prova só marca a continuação do verso na linha de baixo: some quando o verso cabe numa linha
for k in ('X2022_204', 'X2022_28'): out[k]['x'] = _re.sub(r'(<w:t[^>]*>[^<]*)\[(?=[a-zé])', r'\1', _re.sub(r'(<w:t[^>]*>[^<]*)\[(?=[a-zé])', r'\1', out[k]['x']))
# células mescladas: {id: [(tabela, [(linha0, col0, linha1, col1), ...])]} (gridSpan/vMerge; o texto fica na 1ª célula)
MESCLA = json.load(open('rev/mescla.json')) if os.path.exists('rev/mescla.json') else {}
def mescla(x, ti, regs):
    tb = _re.findall(r'<w:tbl>.*?</w:tbl>', x)[ti]
    rows = [_re.findall(r'<w:tc>.*?</w:tc>', r) for r in _re.findall(r'<w:tr>.*?</w:tr>', tb)]
    larg = lambda c: int(_re.search(r'<w:tcW w:w="(\d+)"', c).group(1)); tem = lambda c: bool(_re.sub(r'<[^>]+>', '', c).strip())
    for r0, c0, r1, c1 in regs:
        cel = [rows[r][c] for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]; cheias = [c for c in cel if tem(c)]
        if len(cheias) == 2 and r0 == r1 == 0:  # título partido em duas células: junta o texto na primeira
            corpo = _re.search(r'(<w:r>.*</w:r>)', cheias[1]).group(1); esp = '<w:r><w:t xml:space="preserve"> </w:t></w:r>'
            cheias = [cheias[0].replace('</w:p>', esp + corpo + '</w:p>', 1)]
        assert len(cheias) == 1, ('mescla', [_re.sub(r'<[^>]+>', '', c) for c in cel])
        w = sum(larg(rows[r0][c]) for c in range(c0, c1 + 1)); n = c1 - c0 + 1
        def mk(c, vm):
            c = _re.sub(r'<w:tcW [^>]*/>', f'<w:tcW w:w="{w}" w:type="dxa"/>' + (f'<w:gridSpan w:val="{n}"/>' if n > 1 else '') + vm, c, count=1)
            return c if '<w:vAlign' in c else c.replace('</w:tcPr>', '<w:vAlign w:val="center"/></w:tcPr>', 1)
        for r in range(r0, r1 + 1):
            vm = '' if r1 == r0 else ('<w:vMerge w:val="restart"/>' if r == r0 else '<w:vMerge/>')
            base = cheias[0] if r == r0 else next((c for c in cel if not tem(c)), cel[-1])
            rows[r][c0] = mk(base, vm).replace('<w:jc w:val="left"/>', '<w:jc w:val="center"/>')
            for c in range(c0 + 1, c1 + 1): rows[r][c] = ''
    it = iter(rows)
    def tr(m):
        cs = next(it); ini = m.group(0)[:m.group(0).index('<w:tc>')]
        return ini + ''.join(cs) + '</w:tr>'
    return x.replace(tb, _re.sub(r'<w:tr>.*?</w:tr>', tr, tb), 1)
for k, L in MESCLA.items():
    for ti, regs in L: out[k]['x'] = mescla(out[k]['x'], ti, regs)
# apaga restos de tinta em figuras: {id: {figura: [[x0, y0, x1, y1] em fração da figura]}}
APAGA = json.load(open('rev/apaga.json')) if os.path.exists('rev/apaga.json') else {}
from PIL import ImageDraw as _ID
for k, dd_ in APAGA.items():
    for fg, rs_ in dd_.items():
        im = Image.open(io.BytesIO(base64.b64decode(out[k]['img'][fg].split(',', 1)[1]))).convert('RGB'); W_, H_ = im.size
        for a_, b_, c_, d_ in rs_: _ID.Draw(im).rectangle([a_ * W_, b_ * H_, c_ * W_, d_ * H_], fill='white')
        bf = io.BytesIO(); im.save(bf, 'PNG'); out[k]['img'][fg] = 'data:image/png;base64,' + base64.b64encode(bf.getvalue()).decode()
json.dump(out, open('work/final.json', 'w'), ensure_ascii=False)
print('questões', len(out), 'manuais', nman, 'revisadas', sum(1 for v in out.values() if v['rev']), 'erros', len(erros))
for e in erros: print(' ', e)
