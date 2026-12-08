"""FAMEMA 2020 (PDF escaneado): segmenta as questões pelo OCR (tesseract, camada de texto em ocr/famema2020_ocr.pdf)
e gera work/m2020.json no mesmo formato dos outros anos (x = parágrafos simples do OCR, reg = regiões da questão).
A conversão fina (figuras, fórmulas, versos) fica para a revisão."""
import pymupdf as f, json, re
from xml.sax.saxutils import escape
d = f.open('ocr/famema2020_ocr.pdf'); MID = d[0].rect.width / 2
HEAD = re.compile(r'^QUEST[ÃA]O\s*(\d{1,2})\b', re.I); SHR = re.compile(r'quest(?:ões|ão)\s+(?:de\s+)?(\d{1,2})\s*(?:a|e)\s*(\d{1,2})', re.I)
RP = '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'
def para(t, alt=False):
    t = escape(t)
    if alt:
        m = re.match(r'\(?([A-E])\)\s*(.*)', t)
        return f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/></w:pPr><w:r>{RP}<w:t xml:space="preserve">{m.group(1)})</w:t></w:r><w:r><w:tab/></w:r><w:r>{RP}<w:t xml:space="preserve">{m.group(2)}</w:t></w:r></w:p>'
    return f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="both"/></w:pPr><w:r>{RP}<w:t xml:space="preserve">{t}</w:t></w:r></w:p>'
stream = []  # (pi, col, line_rect, text)
for pi in range(1, len(d)):
    p = d[pi]; H = p.rect.height
    for col in (0, 1):
        ls = []
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                r = f.Rect(l['bbox']); t = re.sub(r'\s+', ' ', ' '.join(s['text'].strip() for s in l['spans'])).strip().lstrip('| ').strip()
                if not t or r.y0 > H - 40: continue
                if (r.x0 + r.x1) / 2 < MID if col == 0 else (r.x0 + r.x1) / 2 >= MID: ls.append((r, t))
        ls.sort(key=lambda a: a[0].y0)
        for r, t in ls: stream.append((pi, col, r, t))
Q = {}; cur = None; shared = None; sh_rng = None
for pi, col, r, t in stream:
    m = HEAD.match(t)
    if m:
        cur = int(m.group(1)); Q[cur] = dict(lines=[], reg={}); 
        if sh_rng and sh_rng[0] <= cur <= sh_rng[1]: Q[cur]['shared'] = list(shared)
        continue
    ms = SHR.search(t)
    if ms and (cur is None or len(Q[cur]['lines']) > 2 and any(re.match(r'\(?E\)', x[3]) for x in Q[cur]['lines'])):
        sh_rng = (int(ms.group(1)), int(ms.group(2))); shared = []; cur = None
    if cur is None:
        if shared is not None: shared.append((pi, col, r, t))
        continue
    Q[cur]['lines'].append((pi, col, r, t))
def build(lines):
    ps = []; prev = None
    for pi, col, r, t in lines:
        alt = bool(re.match(r'\(?[A-E]\)\s', t))
        colr = MID - 22 if col == 0 else 2 * MID - 30
        if prev is None or alt or (r.y0 - prev[2].y1) > 6 or prev[0] != pi or (prev[1] != col) or prev[2].x1 < colr - 18:
            ps.append([alt, t])
        else:
            last = ps[-1][1]
            ps[-1][1] = (last[:-1] + t) if last.endswith('-') else last + ' ' + t
        prev = (pi, col, r)
    return ''.join(para(t, a) for a, t in ps)
res = {}
for n, q in sorted(Q.items()):
    lines = q.get('shared', []) + q['lines']; reg = {}
    for pi, col, r, t in lines:
        k = f'{pi}|{col}'; reg[k] = list(f.Rect(reg[k]) | r) if k in reg else list(r)
    res[str(n)] = dict(x=build(lines), img={}, txt=' '.join(l[3] for l in lines), flags=['ocr'], reg=reg)
json.dump(res, open('work/m2020.json', 'w'), ensure_ascii=False)
print(len(res), [n for n in range(1, 41) if str(n) not in res])
