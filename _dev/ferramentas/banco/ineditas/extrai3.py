"""Extrai as questões AUTORAIS dos cadernos CAD1 AO 3 refeitos no padrão UFU com numeração POR CAPÍTULO
(Matemática 1 e 3, dez. 2026): "CAPÍTULO N – ..." entre as questões; GABARITO com "Capítulo N – ..." e tabela
(linha de números / linha de letras); RESOLUÇÕES com "Capítulo N – ..." e "QUESTÃO NN – Alternativa X".
Oficiais "(UFU 20xx)" não entram. Uso: python3 extrai3.py <arquivo.docx> <SIG> <disciplina> <saida.json>
Saída: lista de {arq, d, cap, capnome, n, g, x, r, img, txt, rtxt} (mesmo formato de extrai2, com cap)."""
import sys, re, json, os, collections, zipfile
from lxml import etree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extrai import NS, q, txt, Estilos, Conv, serializa, blocos, e_maiusc, vazio, mescla

RX_Q = re.compile(r'^\s*QUEST[ÃA]O\s+(\d+)\s*$')
RX_RH = re.compile(r'^\s*QUEST[ÃA]O\s+(\d+)\s*(\(\s*UFU[^)]*\))?\s*[–—-]\s*(?:Alternativa|Gabarito:?)\s*([A-E])\b(.*)$')
RX_CAP = re.compile(r'^\s*CAP[ÍI]TULO\s+(\d+)\s*[–—-]\s*(.+)$', re.I)

def le3(path):
    z = zipfile.ZipFile(path); doc = etree.fromstring(z.read('word/document.xml')); body = doc.find('w:body', NS)
    est = Estilos(z); cv = Conv(z, est); L = list(blocos(body))
    cont = collections.Counter()
    for el in L:
        if etree.QName(el).localname != 'p': continue
        pPr = el.find('w:pPr', NS); sid = None
        if pPr is not None:
            s = pPr.find('w:pStyle', NS); sid = s.get(q('w:val')) if s is not None else None
        base = [est.dr] + est.chain(sid or est.defp, 'rPr')
        for r in el.findall('w:r', NS):
            d = mescla(base + [r.find('w:rPr', NS)], set())
            cont[int(d['sz'].get(q('w:val'))) if 'sz' in d else 20] += len(txt(r))
    cv.base_sz = cont.most_common(1)[0][0] if cont else 21
    modo = 'idx'; cap = None; capn = {}; Qs = []; atual = None; gab = {}; res = {}; rat = None
    for el in L:
        ln = etree.QName(el).localname; t = txt(el).strip()
        if ln == 'p' and t.upper() == 'GABARITO' and Qs: modo = 'g'; atual = None; continue
        if ln == 'p' and t.upper() in ('RESOLUÇÕES', 'RESOLUCOES') and Qs: modo = 'r'; rat = None; continue
        mc = RX_CAP.match(t) if ln == 'p' else None
        if mc:
            cap = int(mc.group(1)); capn.setdefault(cap, mc.group(2).strip())
            if modo == 'idx' and t.isupper(): modo = 'q'
            atual = None; rat = None; continue
        if modo == 'q':
            m = RX_Q.match(t) if ln == 'p' else None
            if m: atual = {'cap': cap, 'n': int(m.group(1)), 'els': []}; Qs.append(atual); continue
            if ln == 'p' and t.upper() == t and t.startswith('MATEMÁTICA'): atual = None; continue
            if atual is not None: atual['els'].append(el)
        elif modo == 'g':
            if ln == 'tbl':
                linhas = [[txt(c).strip() for c in tr.findall('w:tc', NS)] for tr in el.findall('w:tr', NS)]
                for a, b in zip(linhas, linhas[1:]):
                    if a and all(re.fullmatch(r'\d+', x) for x in a if x) and all(re.fullmatch(r'[A-E]?', x) for x in b):
                        for n, l in zip(a, b):
                            if n and l: gab[(cap, int(n))] = l
        elif modo == 'r':
            m = RX_RH.match(t) if ln == 'p' else None
            if m:
                rat = {'n': int(m.group(1)), 'g': m.group(3), 'ufu': bool(m.group(2)) or 'UFU' in m.group(4), 'els': [], 'txt': ''}
                res[(cap, rat['n'])] = rat; continue
            if rat is not None and (t or ln == 'tbl' or el.find('.//w:drawing', NS) is not None or el.find('.//m:oMath', NS) is not None):
                rat['els'].append(el); rat['txt'] += ('\n' if rat['txt'] else '') + t
    return cv, Qs, gab, res, capn

if __name__ == '__main__':
    arq, sig, disc, saida = sys.argv[1:5]; tudo = []
    cv, Qs, gab, res, capn = le3(arq)
    ufu = semres = diverg = semgab = 0
    for qq in Qs:
        els = qq['els'][:]
        while els and vazio(els[0]): els.pop(0)
        while els and vazio(els[-1]): els.pop()
        k = (qq['cap'], qq['n']); r = res.get(k)
        oficial = any(re.match(r'\s*\(\s*UFU\b', txt(e)) for e in els) or any('(UFU' in txt(e) for e in els[:2])
        if oficial or (r and r['ufu']): ufu += 1; continue
        g = r['g'] if r else gab.get(k)
        if r and gab.get(k) and gab[k] != r['g']: diverg += 1; print('  DIVERGE', sig, k, gab[k], r['g'])
        if not g: semgab += 1; print('  SEM GABARITO', k); continue
        if not r: semres += 1
        cv.reset(); x = serializa([b for b in (cv.bloco(e) for e in els) if b is not None]); img = dict(cv.img)
        rx = ''
        if r:
            cv.reset(); rx = serializa([b for b in (cv.bloco(e) for e in r['els']) if b is not None])
            rx = re.sub(r'\{\{IMG:(\w+):', r'{{IMG:R\1:', rx); img.update({('R' + a): v for a, v in cv.img.items()})
        tudo.append({'arq': sig, 'd': disc, 'cap': qq['cap'], 'capnome': capn.get(qq['cap']), 'n': qq['n'], 'g': g, 'x': x, 'r': rx,
                     'img': img, 'txt': '\n'.join(txt(e) for e in els), 'rtxt': r['txt'] if r else ''})
    print(sig, 'questões', len(Qs), '| oficiais UFU', ufu, '| inéditas', len(tudo), '| sem resolução', semres, '| sem gabarito', semgab, '| divergentes', diverg)
    json.dump(tudo, open(saida, 'w'), ensure_ascii=False)
