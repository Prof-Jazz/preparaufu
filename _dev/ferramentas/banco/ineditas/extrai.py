"""Extrai as questões inéditas dos cadernos CAD1 AO 3 para o formato do Banco de Questões.
Uso: python3 extrai.py <saida.json>
Para cada questão: capítulo, número, UFU (se oficial), gabarito, WordML do enunciado (estilos resolvidos em formatação direta),
WordML da resolução, imagens (data URI)."""
import zipfile, re, sys, json, glob, os, io, base64, copy, unicodedata, collections
from lxml import etree
from PIL import Image

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
NS = {'w': W, 'm': M, 'r': R, 'a': A, 'wp': WP}
def q(t): p, l = t.split(':'); return '{%s}%s' % (NS[p], l)
def txt(el): return ''.join(t.text or '' for t in el.iter(q('w:t'), q('m:t')))
def norm(s):
    s = unicodedata.normalize('NFD', s); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s.lower()).strip()

ARQ = {  # arquivo -> (sigla, disciplina)
    '191844a6': ('FIL', 'Filosofia'), '27e9dd45': ('SOC', 'Sociologia'), '691c83dd': ('HIS1', 'História'),
    '74d90d4c': ('BIO4', 'Biologia'), '8f44978e': ('QUI2', 'Química'), '93d7c68a': ('FIS2', 'Física'),
    'Geografia_1': ('GEO1', 'Geografia'), 'Geografia_2': ('GEO2', 'Geografia'), 'a652845f': ('FIS1', 'Física'),
    'a8a849ff': ('QUI13', 'Química'), 'b1151411': ('BIO3', 'Biologia')}

# ---------- estilos ----------
class Estilos:
    def __init__(self, z):
        self.st = {}; self.dp = None; self.dr = None
        try: s = etree.fromstring(z.read('word/styles.xml'))
        except KeyError: return
        dd = s.find('w:docDefaults', NS)
        if dd is not None:
            self.dp = dd.find('w:pPrDefault/w:pPr', NS); self.dr = dd.find('w:rPrDefault/w:rPr', NS)
        for e in s.findall('w:style', NS):
            b = e.find('w:basedOn', NS)
            self.st[e.get(q('w:styleId'))] = {'type': e.get(q('w:type')), 'based': b.get(q('w:val')) if b is not None else None,
                'pPr': e.find('w:pPr', NS), 'rPr': e.find('w:rPr', NS), 'tblPr': e.find('w:tblPr', NS),
                'default': e.get(q('w:default')) in ('1', 'true')}
        self.defp = next((k for k, v in self.st.items() if v['type'] == 'paragraph' and v['default']), None)
        self.deft = next((k for k, v in self.st.items() if v['type'] == 'table' and v['default']), None)
    def chain(self, sid, campo):
        out = []; seen = set()
        while sid and sid in self.st and sid not in seen:
            seen.add(sid); e = self.st[sid][campo]
            if e is not None: out.insert(0, e)
            sid = self.st[sid]['based']
        return out

MESCLA_ATTR = {'ind', 'spacing', 'rFonts', 'shd', 'lang'}
SKIP_P = {'pStyle', 'rPr', 'sectPr', 'pPrChange', 'numPr', 'outlineLvl'}
SKIP_R = {'rStyle', 'rPrChange', 'rFonts', 'lang', 'szCs', 'bCs', 'iCs', 'kern', 'noProof', 'w', 'spacing', 'webHidden', 'specVanish'}
def mescla(camadas, skip):
    res = collections.OrderedDict()
    for c in camadas:
        if c is None: continue
        for ch in c:
            if not isinstance(ch.tag, str): continue
            ln = etree.QName(ch).localname
            if ln in skip: continue
            if ln in MESCLA_ATTR and ln in res:
                n = copy.deepcopy(res[ln])
                for k, v in ch.attrib.items(): n.set(k, v)
                # firstLine e hanging se excluem
                if ln == 'ind':
                    if ch.get(q('w:hanging')) is not None and n.get(q('w:firstLine')) is not None and ch.get(q('w:firstLine')) is None: del n.attrib[q('w:firstLine')]
                    if ch.get(q('w:firstLine')) is not None and n.get(q('w:hanging')) is not None and ch.get(q('w:hanging')) is None: del n.attrib[q('w:hanging')]
                res[ln] = n
            else: res[ln] = copy.deepcopy(ch)
    return res

ORDEM_P = ['keepNext', 'keepLines', 'pageBreakBefore', 'widowControl', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens', 'spacing', 'ind', 'contextualSpacing', 'jc', 'textAlignment', 'outlineLvl']
ORDEM_R = ['b', 'i', 'caps', 'smallCaps', 'strike', 'dstrike', 'color', 'sz', 'highlight', 'u', 'shd', 'vertAlign']
def monta(tag, d, ordem):
    e = etree.Element(q(tag))
    for k in ordem:
        if k in d: e.append(d.pop(k))
    for k, v in d.items(): e.append(v)
    return e

# ---------- imagens ----------
class Midia:
    def __init__(self, z):
        self.z = z; self.rels = {}
        rel = etree.fromstring(z.read('word/_rels/document.xml.rels'))
        for r in rel: self.rels[r.get('Id')] = r.get('Target')
        self.cache = {}
    def data_uri(self, rid):
        if rid in self.cache: return self.cache[rid]
        t = self.rels[rid]; p = 'word/' + t if not t.startswith('/') else t[1:]
        b = self.z.read(p); im = Image.open(io.BytesIO(b)); im.load()
        if im.width > 1000:
            im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
        tem_alfa = im.mode in ('RGBA', 'LA', 'P') and ('transparency' in im.info or im.mode in ('RGBA', 'LA'))
        if tem_alfa:
            bg = Image.new('RGB', im.size, (255, 255, 255)); im2 = im.convert('RGBA'); bg.paste(im2, mask=im2.split()[3]); im = bg
        im = im.convert('RGB')
        cores = len(im.getcolors(4096) or []) if im.getcolors(4096) else 9999
        out = io.BytesIO()
        if cores <= 256 and cores > 0:
            im.quantize(colors=max(2, cores)).save(out, 'PNG', optimize=True); uri = 'data:image/png;base64,'
        else:
            im.save(out, 'JPEG', quality=82, optimize=True); uri = 'data:image/jpeg;base64,'
        uri += base64.b64encode(out.getvalue()).decode()
        self.cache[rid] = uri; return uri

# ---------- conversão de um bloco (p ou tbl) para WordML direto ----------
class Conv:
    def __init__(self, z, est):
        self.est = est; self.mid = Midia(z); self.img = {}; self.nimg = 0; self.base_sz = 21
    def reset(self): self.img = {}; self.nimg = 0
    def para(self, p, tbl_layer=None):
        p = copy.deepcopy(p)
        pPr = p.find('w:pPr', NS)
        sid = None
        if pPr is not None:
            s = pPr.find('w:pStyle', NS); sid = s.get(q('w:val')) if s is not None else None
        if sid is None: sid = self.est.defp
        tlp, tlr = (tbl_layer or (None, None))
        cam_p = [self.est.dp, tlp] + self.est.chain(sid, 'pPr') + [pPr]
        cam_r_base = [self.est.dr, tlr] + self.est.chain(sid, 'rPr')
        novo = monta('w:pPr', mescla(cam_p, SKIP_P), ORDEM_P)
        if pPr is not None: p.remove(pPr)
        p.insert(0, novo)
        for r in list(p.iter(q('w:r'))):
            if r.getparent() is not None and etree.QName(r.getparent()).namespace == M: continue
            self.run(r, cam_r_base)
        return p
    def run(self, r, base):
        rPr = r.find('w:rPr', NS); rs = None
        if rPr is not None:
            s = rPr.find('w:rStyle', NS); rs = s.get(q('w:val')) if s is not None else None
        d = mescla(base + self.est.chain(rs, 'rPr') + [rPr], SKIP_R)
        if 'sz' in d:
            v = int(d['sz'].get(q('w:val')))
            nv = round(v * 21 / self.base_sz)
            if nv == 21: del d['sz']
            else: d['sz'].set(q('w:val'), str(nv))
        for k in ('b', 'i', 'caps', 'strike'):
            if k in d and d[k].get(q('w:val')) in ('0', 'false', 'off'): del d[k]
        if 'color' in d and d['color'].get(q('w:val')) in ('000000', 'auto'): del d['color']
        if 'shd' in d and (d['shd'].get(q('w:fill')) in (None, 'auto', 'FFFFFF')): del d['shd']
        novo = monta('w:rPr', d, ORDEM_R)
        if rPr is not None: r.remove(rPr)
        if len(novo): r.insert(0, novo)
        dr = r.find('w:drawing', NS)
        if dr is not None:
            bl = dr.find('.//a:blip', NS); ext = dr.find('.//wp:extent', NS)
            if bl is not None and ext is not None:
                rid = bl.get(q('r:embed')); self.nimg += 1; k = 'F%d' % self.nimg
                self.img[k] = self.mid.data_uri(rid)
                ph = etree.Element('PH'); ph.set('k', k); ph.set('cx', ext.get('cx')); ph.set('cy', ext.get('cy'))
                r.getparent().replace(r, ph)
    def tabela(self, t):
        t = copy.deepcopy(t)
        tblPr = t.find('w:tblPr', NS); sid = None
        if tblPr is not None:
            s = tblPr.find('w:tblStyle', NS)
            if s is not None: sid = s.get(q('w:val')); tblPr.remove(s)
        if sid is None: sid = self.est.deft
        camadas_t = self.est.chain(sid, 'tblPr')
        if tblPr is not None:
            d = mescla(camadas_t + [tblPr], set()); novo = monta('w:tblPr', d, [])
            t.replace(tblPr, novo)
        lay = (next(iter(self.est.chain(sid, 'pPr')[-1:]), None), next(iter(self.est.chain(sid, 'rPr')[-1:]), None))
        for p in list(t.iter(q('w:p'))):
            p.getparent().replace(p, self.para(p, lay))
        return t
    def bloco(self, el):
        ln = etree.QName(el).localname
        if ln == 'p': return self.para(el)
        if ln == 'tbl': return self.tabela(el)
        return None

def serializa(els):
    s = ''.join(etree.tostring(e, encoding='unicode') for e in els)
    s = re.sub(r' xmlns(:\w+)?="[^"]*"', '', s)
    s = re.sub(r' (w14|w15|wp14|mc|w16\w*):\w+="[^"]*"', '', s)
    s = re.sub(r' w:rsid\w*="[^"]*"', '', s)
    s = re.sub(r'<PH k="(\w+)" cx="(\d+)" cy="(\d+)"/>', r'{{IMG:\1:\2:\3}}', s)
    s = re.sub(r'<w:proofErr[^>]*/>|<w:bookmark(Start|End)[^>]*/>|<w:lastRenderedPageBreak/>', '', s)
    return s

# ---------- leitura do caderno ----------
RX_Q = re.compile(r'^\s*QUEST[ÃA]O\s+(\d+)\s*(\((UFU[^)]*)\))?\s*$')
RX_QINI = re.compile(r'^\s*QUEST[ÃA]O\s+(\d+)')
RX_CAP = re.compile(r'^\s*(?:CAP[ÍI]TULO|Cap[íi]tulo)\s+(\d+)\s*[–—-]\s*(.+?)\s*$')
RX_CAPNUM = re.compile(r'^\s*CAP[ÍI]TULO\s+(\d+)\s*$')
RX_AREA = re.compile(r'^\s*(?:QU[ÍI]MICA|F[ÍI]SICA|BIOLOGIA|HIST[ÓO]RIA|GEOGRAFIA)\s+\d+\s*[–—-]\s*(.+?)\s*$')
RX_RES = re.compile(r'^\s*Quest[ãa]o\s+(\d+)\s*(?:\([^)]*\)\s*)?[–—-]\s*')
RX_GABL = re.compile(r'^\s*(\d+\s*[-–]\s*[A-E]\s*)+$')

def blocos(body):
    """achata: tabela de uma célula que contém a questão vira os blocos de dentro"""
    for el in body:
        ln = etree.QName(el).localname
        if ln == 'tbl':
            cels = el.findall('w:tr/w:tc', NS)
            t = txt(el).strip()
            if RX_QINI.match(t) and len(el.findall('w:tr', NS)) == 1 and len(cels) == 1:
                for c in cels[0]:
                    if etree.QName(c).localname in ('p', 'tbl'): yield c
                continue
        if ln in ('p', 'tbl'): yield el

def e_maiusc(t):
    letras = [c for c in t if c.isalpha()]
    return len(letras) >= 6 and all(c.isupper() for c in letras) and re.fullmatch(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇÀÜ0-9 ,.:;()'\-–—/]+", t) is not None

def chave_cap(t):
    t = re.sub(r'^\s*(?:CAP[ÍI]TULO|Cap[íi]tulo)\s+\d+\s*[–—-]\s*', '', t)
    t = re.sub(r'^\s*(?:QU[ÍI]MICA|F[ÍI]SICA|BIOLOGIA)\s+\d+\s*[–—-]\s*', '', t, flags=re.I)
    return norm(t)

def le(path):
    z = zipfile.ZipFile(path); doc = etree.fromstring(z.read('word/document.xml')); body = doc.find('w:body', NS)
    est = Estilos(z); cv = Conv(z, est)
    L = list(blocos(body))
    # tamanho de letra do corpo (mais comum)
    cont = collections.Counter()
    for el in L:
        if etree.QName(el).localname != 'p': continue
        pPr = el.find('w:pPr', NS); sid = None
        if pPr is not None:
            s = pPr.find('w:pStyle', NS); sid = s.get(q('w:val')) if s is not None else None
        base = [est.dr] + est.chain(sid or est.defp, 'rPr')
        for r in el.findall('w:r', NS):
            d = mescla(base + [r.find('w:rPr', NS)], set())
            sz = int(d['sz'].get(q('w:val'))) if 'sz' in d else 20
            cont[sz] += len(txt(r))
    cv.base_sz = cont.most_common(1)[0][0] if cont else 21
    modo = 'q'; caps = []; cap = None; questoes = []; atual = None; gab = {}; res = {}; rat = None; capnum_pend = None; viu_q = False
    for el in L:
        ln = etree.QName(el).localname; t = txt(el).strip(); tn = t.upper()
        if ln == 'p' and viu_q and tn in ('GABARITO', 'RESOLUÇÕES', 'RESOLUCOES', 'RESPOSTAS E RESOLUÇÕES', 'GABARITO E RESOLUÇÕES'):
            modo = 'g' if tn == 'GABARITO' else 'r'; atual = None; rat = None; continue
        if ln == 'p':
            m = RX_CAPNUM.match(t)
            if m: capnum_pend = int(m.group(1)); continue
            titulo = None
            m = RX_CAP.match(t)
            if m: titulo = m.group(2)
            elif RX_AREA.match(t): titulo = RX_AREA.match(t).group(1)
            elif capnum_pend is not None and e_maiusc(t): titulo = t
            elif modo in ('g', 'r') and e_maiusc(t) and not RX_GABL.match(t) and len(t) < 90 and el.find('.//m:oMath', NS) is None: titulo = t
            if titulo is not None and (modo != 'q' or atual is None or capnum_pend is not None or RX_CAP.match(t) or RX_AREA.match(t)):
                k = chave_cap(titulo); cap = k; capnum_pend = None
                if modo == 'q' and k not in [c[0] for c in caps]: caps.append((k, titulo))
                atual = None; rat = None; continue
            capnum_pend = None
        if modo == 'q':
            m = RX_QINI.match(t) if ln == 'p' else None
            if m and len(t) < 40:
                viu_q = True
                mu = re.search(r'\((UFU[^)]*)\)', t)
                atual = {'cap': cap, 'n': int(m.group(1)), 'ufu': mu.group(1) if mu else None, 'els': []}
                questoes.append(atual); continue
            if atual is not None:
                if ln == 'p' and not atual['els'] and re.match(r'^\(UFU[^)]*\)$', t): atual['ufu'] = t.strip('()'); continue
                atual['els'].append(el)
        elif modo == 'g':
            if ln == 'p' and RX_GABL.match(t) and cap:
                for n, l in re.findall(r'(\d+)\s*[-–]\s*([A-E])', t): gab[(cap, int(n))] = l
        else:
            if ln == 'p' and RX_GABL.match(t) and cap:
                for n, l in re.findall(r'(\d+)\s*[-–]\s*([A-E])', t): gab[(cap, int(n))] = l
                continue
            m = RX_RES.match(t) if ln == 'p' else None
            if m and cap:
                rat = {'els': [el], 'txt': t}; res[(cap, int(m.group(1)))] = rat; continue
            if rat is not None and (t or ln == 'tbl' or el.find('.//w:drawing', NS) is not None or el.find('.//m:oMath', NS) is not None):
                rat['els'].append(el); rat['txt'] += '\n' + t
    return z, est, cv, caps, questoes, gab, res

def tira_prefixo(p, rx):
    """remove do começo do parágrafo o texto que casa com rx (pode atravessar runs)"""
    ts = list(p.iter(q('w:t')))
    s = ''.join(x.text or '' for x in ts); m = rx.match(s)
    if not m: return
    n = m.end()
    for x in ts:
        tl = len(x.text or '')
        if n <= 0: break
        cut = min(n, tl); x.text = (x.text or '')[cut:]; n -= cut

def gab_res(t):
    for rx in (r'Gabarito:?\s*([A-E])\b', r'^\s*Quest[ãa]o\s+\d+\s*[–—-]\s*Alternativa\s+([A-E])\b', r'\(alternativa\s+([A-E])\)', r'[Aa]lternativa\s+([A-E])\s+correta'):
        m = re.search(rx, t, re.M)
        if m: return m.group(1)
    return None

def vazio(el):
    return not txt(el).strip() and el.find('.//w:drawing', NS) is None and el.find('.//m:oMath', NS) is None and etree.QName(el).localname == 'p'

if __name__ == '__main__':
    saida = sys.argv[1]; tudo = []; rel = []
    for f in sorted(glob.glob('/home/claude/ined/src/*.docx')):
        sig, disc = next(v for k, v in ARQ.items() if k in f)
        z, est, cv, caps, questoes, gab, res = le(f)
        nomes = {k: t for k, t in caps}
        semgab = []; diverg = []; semres = []; ni = 0
        for qq in questoes:
            if qq['ufu']: continue
            k = (qq['cap'], qq['n']); g = gab.get(k); r = res.get(k)
            gr = gab_res(r['txt']) if r else None
            if not g and gr: g = gr
            if not g: semgab.append(k)
            if g and gr and g != gr: diverg.append((k, g, gr))
            if not r: semres.append(k)
            els = qq['els'][:]
            while els and vazio(els[-1]): els.pop()
            while els and vazio(els[0]): els.pop(0)
            cv.reset(); xs = [cv.bloco(e) for e in els]; x = serializa([e for e in xs if e is not None]); img = dict(cv.img)
            rx = ''
            if r:
                cv.reset(); rels = [cv.bloco(e) for e in r['els']]
                if rels and rels[0] is not None: tira_prefixo(rels[0], RX_RES)
                rx = serializa([e for e in rels if e is not None]); rimg = {('R' + k2): v for k2, v in cv.img.items()}
                rx = re.sub(r'\{\{IMG:(\w+):', r'{{IMG:R\1:', rx); img.update(rimg)
            capi = [c[0] for c in caps].index(qq['cap']) + 1 if qq['cap'] in [c[0] for c in caps] else 0
            tudo.append({'arq': sig, 'd': disc, 'cap': capi, 'capt': nomes.get(qq['cap'], qq['cap']), 'n': qq['n'], 'g': g, 'x': x, 'r': rx, 'img': img,
                         'txt': '\n'.join(txt(e) for e in els), 'rtxt': r['txt'] if r else ''})
            ni += 1
        rel.append((sig, len(caps), len(questoes), ni, len(semgab), semgab[:3], len(diverg), diverg[:4], len(semres), semres[:3]))
    for r in rel: print(r)
    json.dump(tudo, open(saida, 'w'), ensure_ascii=False)
    print('total', len(tudo), round(os.path.getsize(saida) / 1e6, 1), 'MB')
