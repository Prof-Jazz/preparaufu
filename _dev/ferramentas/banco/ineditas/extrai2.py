"""Extrai as questões AUTORAIS dos cadernos novos no padrão UFU (Química 01 Eletroquímica, Química 02 Soluções,
História e Geopolítica 01/02/03 — dez. 2026) para o formato do Banco de Questões (aba Inéditas).
Formato desses cadernos: "QUESTÃO NN" (no corpo ou dentro de uma caixa de uma célula), títulos de parte em maiúsculas,
oficiais marcadas com "(UFU 20xx)" no início do enunciado (não entram), GABARITO em tabela e, depois,
"QUESTÃO NN – Alternativa X" ou "QUESTÃO NN – Gabarito: X" seguido da resolução comentada.
Uso: python3 extrai2.py <pasta_dos_docx> <saida.json>
Reaproveita estilos, imagens e conversão para WordML direto de extrai.py."""
import sys, re, json, glob, os, collections, zipfile
from lxml import etree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extrai import NS, q, txt, Estilos, Conv, serializa, blocos, e_maiusc, tira_prefixo, vazio, mescla

ARQ2 = {  # trecho do nome do arquivo -> (sigla, disciplina)
    'Caderno01_Eletroquimica': ('QEL', 'Química'), 'Caderno02_Solucoes': ('QSO', 'Química'),
    'CADERNO_01_UFU_2026_Hist': ('HG1', 'História'), 'CADERNO_02_UFU_2026-2_Hist': ('HG2', 'História'),
    'CADERNO_03_UFU_2026-2_Europa': ('HG3', 'História')}
RX_Q = re.compile(r'^\s*QUEST[ÃA]O\s+(\d+)\s*$')
RX_RH = re.compile(r'^\s*QUEST[ÃA]O\s+(\d+)\s*[–—-]\s*(?:Alternativa|Gabarito:?)\s*([A-E])\b(.*)$')
SECOES = ('GABARITO', 'RESOLUÇÕES', 'RESOLUCOES', 'GABARITO COMENTADO', 'GABARITO E RESOLUÇÕES', 'RESOLUÇÕES COMENTADAS')

def le2(path):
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
    modo = 'q'; parte = None; Qs = []; atual = None; gab = {}; res = {}; rat = None
    for el in L:
        ln = etree.QName(el).localname; t = txt(el).strip()
        if ln == 'p' and t.upper() in SECOES and Qs:
            modo = 'g'; atual = None; rat = None; continue
        if modo == 'q':
            m = RX_Q.match(t) if ln == 'p' else None
            if m:
                atual = {'n': int(m.group(1)), 'parte': parte, 'els': []}; Qs.append(atual); continue
            if ln == 'p' and e_maiusc(t) and len(t) < 110 and el.find('.//m:oMath', NS) is None and el.find('.//w:drawing', NS) is None:
                parte = t; atual = None; continue   # título de parte/capítulo entre questões
            if atual is not None: atual['els'].append(el)
        else:
            if ln == 'tbl' and rat is None:   # tabela do gabarito
                linhas = [[txt(c).strip() for c in tr.findall('w:tc', NS)] for tr in el.findall('w:tr', NS)]
                for row in linhas:
                    for cel in row:
                        for n, l in re.findall(r'(\d+)\s*[–—-]\s*([A-E])\b', cel): gab[int(n)] = l
                for a, b in zip(linhas, linhas[1:]):   # linha de números seguida da linha de letras
                    if a and all(re.fullmatch(r'\d+', x) for x in a if x) and all(re.fullmatch(r'[A-E]?', x) for x in b):
                        for n, l in zip(a, b):
                            if n and l: gab[int(n)] = l
                continue
            m = RX_RH.match(t) if ln == 'p' else None
            if m:
                rat = {'n': int(m.group(1)), 'g': m.group(2), 'ufu': 'UFU' in m.group(3), 'els': [], 'txt': ''}
                res[rat['n']] = rat; continue
            if rat is not None:
                if ln == 'p' and e_maiusc(t) and len(t) < 110: continue
                if t or ln == 'tbl' or el.find('.//w:drawing', NS) is not None or el.find('.//m:oMath', NS) is not None:
                    rat['els'].append(el); rat['txt'] += ('\n' if rat['txt'] else '') + t
    return cv, Qs, gab, res

if __name__ == '__main__':
    pasta, saida = sys.argv[1], sys.argv[2]; tudo = []
    for f in sorted(glob.glob(os.path.join(pasta, '*.docx'))):
        k = next((k for k in ARQ2 if k in f), None)
        if not k: continue
        sig, disc = ARQ2[k]; cv, Qs, gab, res = le2(f)
        ufu = semres = diverg = 0
        for qq in Qs:
            els = qq['els'][:]
            while els and vazio(els[0]): els.pop(0)
            while els and vazio(els[-1]): els.pop()
            t0 = txt(els[0]).strip() if els else ''
            r = res.get(qq['n'])
            # a marca "(UFU 20xx)" pode vir depois da fonte de um mapa ou gráfico, não só no início
            oficial = any(re.match(r'\s*\(\s*UFU\b', txt(e)) for e in els)
            if oficial or (r and r['ufu']): ufu += 1; continue
            g = r['g'] if r else gab.get(qq['n'])
            if r and gab.get(qq['n']) and gab[qq['n']] != r['g']: diverg += 1; print('  DIVERGE', sig, qq['n'], gab[qq['n']], r['g'])
            if not r: semres += 1
            cv.reset(); x = serializa([b for b in (cv.bloco(e) for e in els) if b is not None]); img = dict(cv.img)
            rx = ''
            if r:
                cv.reset(); rx = serializa([b for b in (cv.bloco(e) for e in r['els']) if b is not None])
                rx = re.sub(r'\{\{IMG:(\w+):', r'{{IMG:R\1:', rx); img.update({('R' + a): v for a, v in cv.img.items()})
            tudo.append({'arq': sig, 'd': disc, 'n': qq['n'], 'parte': qq['parte'], 'g': g, 'x': x, 'r': rx, 'img': img,
                         'txt': '\n'.join(txt(e) for e in els), 'rtxt': r['txt'] if r else ''})
        print(sig, 'questões', len(Qs), '| oficiais UFU', ufu, '| inéditas', len(Qs) - ufu, '| sem resolução', semres, '| gabarito divergente', diverg)
    json.dump(tudo, open(saida, 'w'), ensure_ascii=False)
    print('total', len(tudo), round(os.path.getsize(saida) / 1e6, 1), 'MB')
