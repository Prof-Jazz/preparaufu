"""Aplica as revisões (rev/res/res_*.json) sobre a extração automática e gera work/final_<ano>.json.
Bloco de figura nova: ["fig", ["R1", largura_pt]] + "recortes": {"R1": [x0, y0, x1, y1]} em pixels de orig/<id>.jpg (150 dpi)."""
import json, glob, sys, io, base64, re
sys.path.insert(0, '/home/claude/fuv/rev/lib')
import mathx, pymupdf as f
from aplica_lib import norm_blocks, monta
from PIL import Image
PDF = {2021: 'fuvest2021_1fase_prova', 2022: 'fuvest2022_1fase_prova_V', 2023: 'fuvest2023_1fase_prova_K', 2024: 'fuvest2024_1fase_prova_K', 2025: 'fuvest2025_1fase_prova_V1', 2026: 'fuvest2026_1fase_prova_V1'}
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
            elif kk in ('recortes', 'recortes_ext'): base[kk] = {**(base.get(kk) or {}), **vv}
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
        qid = f'F{ano}_{int(n):02d}'; r = R.get(qid)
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
for k in out: out[k]['x'] = frac_gap(out[k]['x'])
# textos com referência a linhas (L. n): linhas numeradas com a quebra da prova (OCR da coluna)
from numera_linhas import numera, ocr_lines
LC = ocr_lines(18, 0, 60, 330)[:16]; LE = ocr_lines(16, 1, 55, 400)[:26]
for k in ('F2021_63', 'F2021_64', 'F2021_65'): out[k]['x'] = numera(out[k]['x'], 0, 0, LC, False)
for k in ('F2021_56', 'F2021_57', 'F2021_58'): out[k]['x'] = numera(out[k]['x'], 0, 6, LE, True)
json.dump(out, open('work/final.json', 'w'), ensure_ascii=False)
print('questões', len(out), 'manuais', nman, 'revisadas', sum(1 for v in out.values() if v['rev']), 'erros', len(erros))
for e in erros: print(' ', e)
