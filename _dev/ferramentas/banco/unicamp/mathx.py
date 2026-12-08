"""Mini-LaTeX -> OMML e montagem de questões convertidas à mão.
Uso: q(id, blocos) onde cada bloco é ('p'|'pi'|'alt'|'item'|'ref'|'cap'|'eq'|'fig', conteúdo).
Texto com $...$ vira equação inline; '**x**' negrito; '_x_' não é usado (itálico só via \\it{...})."""
import re, json, sys
sys.path.insert(0, '/home/claude/fuv/rev/lib')
from xml.sax.saxutils import escape

SYM = {r'\pi': 'π', r'\cdot': '⋅', r'\times': '×', r'\le': '≤', r'\ge': '≥', r'\ne': '≠', r'\pm': '±', r'\infty': '∞',
       r'\alpha': 'α', r'\beta': 'β', r'\theta': 'θ', r'\Delta': 'Δ', r'\in': '∈', r'\cup': '∪', r'\cap': '∩', r'\angle': '∠',
       r'\degree': '°', r'\to': '→', r'\Rightarrow': '⇒', r'\ldots': '…', r'\rho': 'ρ', r'\lambda': 'λ', r'\mu': 'μ', r'\omega': 'ω',
       r'\sigma': 'σ', r'\varphi': 'φ', r'\%': '%', r'\,': ' ', r'\;': ' ', r'\quad': '  ', r'\{': '{', r'\}': '}', r'\circ': '∘', r'\div': '÷',
       r'\approx': '≈', r'\cong': '≅', r'\equiv': '≡', r'\mid': '∣', r'\perp': '⊥', r'\parallel': '∥', r'\triangle': '△', r'\sim': '∼', r'\ell': 'ℓ', r'\R': 'ℝ', r'\simeq': '≃', r'\N': 'ℕ', r'\Z': 'ℤ', r'\Q': 'ℚ', r'\gamma': 'γ', r'\delta': 'δ', r'\phi': 'ϕ', r'\epsilon': 'ε', r'\varepsilon': 'ε', r'\tau': 'τ', r'\eta': 'η', r'\kappa': 'κ', r'\nu': 'ν', r'\xi': 'ξ', r'\psi': 'ψ', r'\Omega': 'Ω', r'\Sigma': 'Σ', r'\Phi': 'Φ', r'\Gamma': 'Γ', r'\Lambda': 'Λ', r'\Theta': 'Θ', r'\Pi': 'Π', r'\leftarrow': '←', r'\rightarrow': '→', r'\leftrightarrow': '↔', r'\rightleftharpoons': '⇌', r'\Leftrightarrow': '⇔', r'\neq': '≠', r'\leq': '≤', r'\geq': '≥', r'\subset': '⊂', r'\subseteq': '⊆', r'\notin': '∉', r'\emptyset': '∅', r'\forall': '∀', r'\exists': '∃', r'\cdots': '⋯', r'\dots': '…', r'\prime': '′', r'\partial': '∂', r'\nabla': '∇', r'\propto': '∝', r'\ll': '≪', r'\gg': '≫', r'\hbar': 'ℏ', r'\AA': 'Å', r'\ ': ' ', r'\!': '', r'\:': ' ', r'\mathrm': '', r'\longrightarrow': '⟶', r'\Longrightarrow': '⟹', r'\mapsto': '↦', r'\setminus': '∖', r'\supset': '⊃', r'\deg': '°', r'\bullet': '•', r'\star': '⋆'}
FN = ['sen', 'sin', 'cos', 'tg', 'tan', 'log', 'ln', 'det', 'cotg', 'sec', 'cossec', 'lim']
RP = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'

def mr(t, plain=False):
    if not t: return ''
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ''
    return f'<m:r>{sty}{RP}<m:t xml:space="preserve">{escape(t)}</m:t></m:r>'

class P:
    def __init__(s, src): s.s = src; s.i = 0
    def peek(s): return s.s[s.i] if s.i < len(s.s) else ''
    def group(s):
        while s.peek() == ' ': s.i += 1
        if s.peek() == '{':
            s.i += 1; out = s.seq('}'); s.i += 1; return out
        if s.peek() == '\\':
            return s.atom_cmd()
        c = s.peek(); s.i += 1; return mr(c, plain=not c.isalpha())
    def opt(s):
        if s.peek() == '[':
            j = s.s.index(']', s.i); v = s.s[s.i + 1:j]; s.i = j + 1; return P(v).seq('')
        return None
    def atom_cmd(s):
        m = re.match(r'\\([A-Za-z]+|.)', s.s[s.i:]); cmd = '\\' + m.group(1); s.i += len(m.group(0))
        if cmd == r'\frac': a = s.group(); b = s.group(); return f'<m:f><m:num>{a}</m:num><m:den>{b}</m:den></m:f>'
        if cmd == r'\sqrt':
            n = s.opt(); a = s.group()
            if n: return f'<m:rad><m:deg>{n}</m:deg><m:e>{a}</m:e></m:rad>'
            return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{a}</m:e></m:rad>'
        if cmd == r'\binom': a = s.group(); b = s.group(); return f'<m:d><m:dPr><m:begChr m:val="("/><m:endChr m:val=")"/></m:dPr><m:e><m:f><m:fPr><m:type m:val="noBar"/></m:fPr><m:num>{a}</m:num><m:den>{b}</m:den></m:f></m:e></m:d>'
        if cmd == r'\underbrace': a = s.group(); b = s.group(); return f'<m:limLow><m:e><m:groupChr><m:groupChrPr><m:chr m:val="&#9183;"/><m:pos m:val="bot"/><m:vertJc m:val="top"/></m:groupChrPr><m:e>{a}</m:e></m:groupChr></m:e><m:lim>{b}</m:lim></m:limLow>'
        if cmd == r'\abs': a = s.group(); return f'<m:d><m:dPr><m:begChr m:val="|"/><m:endChr m:val="|"/></m:dPr><m:e>{a}</m:e></m:d>'
        if cmd == r'\overline': a = s.group(); return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{a}</m:e></m:bar>'
        if cmd in (r'\hat', r'\widehat'): a = s.group(); return f'<m:acc><m:accPr><m:chr m:val="&#770;"/></m:accPr><m:e>{a}</m:e></m:acc>'
        if cmd == r'\vec': a = s.group(); return f'<m:acc><m:accPr><m:chr m:val="&#8407;"/></m:accPr><m:e>{a}</m:e></m:acc>'
        if cmd == r'\text':
            j = s.s.index('}', s.i); t = s.s[s.i + 1:j]; s.i = j + 1; return mr(t, plain=True)
        if cmd == r'\left':
            c = s.peek(); s.i += 1
            depth = 0; j = s.i
            while j < len(s.s):
                if s.s.startswith(r'\left', j): depth += 1
                elif s.s.startswith(r'\right', j):
                    if depth == 0: break
                    depth -= 1
                j += 1
            inner = P(s.s[s.i:j]).seq(''); e = s.s[j + 6]; s.i = j + 7
            b = '' if c == '.' else c; en = '' if e == '.' else e
            return f'<m:d><m:dPr><m:begChr m:val="{escape(b)}"/><m:endChr m:val="{escape(en)}"/></m:dPr><m:e>{inner}</m:e></m:d>'
        if cmd == r'\begin':
            j = s.s.index('}', s.i); env = s.s[s.i + 1:j]; s.i = j + 1
            k = s.s.index(r'\end{' + env + '}', s.i); body = s.s[s.i:k]; s.i = k + len(r'\end{' + env + '}')
            rows = [r for r in re.split(r'\\\\', body) if r.strip()]
            mm = '<m:m>' + ''.join('<m:mr>' + ''.join(f'<m:e>{P(c.strip()).seq("")}</m:e>' for c in r.split('&')) + '</m:mr>' for r in rows) + '</m:m>'
            ch = {'bmatrix': '[]', 'pmatrix': '()', 'vmatrix': '||', 'cases': '{'}.get(env, '()')
            if env == 'cases':
                return f'<m:d><m:dPr><m:begChr m:val="{{"/><m:endChr m:val=""/></m:dPr><m:e>{mm}</m:e></m:d>'
            return f'<m:d><m:dPr><m:begChr m:val="{ch[0]}"/><m:endChr m:val="{ch[1]}"/></m:dPr><m:e>{mm}</m:e></m:d>'
        if cmd in (r'\sum', r'\prod', r'\int'):
            ch = {r'\sum': '∑', r'\prod': '∏', r'\int': '∫'}[cmd]; sub = sup = ''
            for _ in range(2):
                if s.peek() == '_': s.i += 1; sub = s.group()
                elif s.peek() == '^': s.i += 1; sup = s.group()
            body = s.seq_stop('=}')
            hide = ('<m:subHide m:val="1"/>' if not sub else '') + ('<m:supHide m:val="1"/>' if not sup else '')
            loc = 'undOvr' if cmd != r'\int' else 'subSup'
            return f'<m:nary><m:naryPr><m:chr m:val="{ch}"/><m:limLoc m:val="{loc}"/>{hide}</m:naryPr><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup><m:e>{body}</m:e></m:nary>'
        if cmd == r'\mathbb':
            a = s.s[s.i:]; m2 = re.match(r'\{?\s*([A-Za-z])\s*\}?', a); s.i += len(m2.group(0))
            return mr({'R': 'ℝ', 'N': 'ℕ', 'Z': 'ℤ', 'Q': 'ℚ', 'C': 'ℂ', 'I': '𝕀'}.get(m2.group(1), m2.group(1)), plain=True)
        if cmd in (r'\mathbf', r'\textbf', r'\boldsymbol'):
            a = s.group(); return a.replace('<m:r>', '<m:r><m:rPr><m:sty m:val="b"/></m:rPr>').replace('<m:rPr><m:sty m:val="b"/></m:rPr><m:rPr><m:sty m:val="p"/></m:rPr>', '<m:rPr><m:sty m:val="b"/></m:rPr>')
        if cmd in (r'\textcolor', r'\color'):
            j = s.s.index('}', s.i); cor = s.s[s.i + 1:j].lstrip('#'); s.i = j + 1; a = s.group()
            return a.replace('<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>', f'<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:color w:val="{cor}"/>')
        if cmd[1:] in FN: return mr(cmd[1:], plain=True)
        if cmd in SYM: return mr(SYM[cmd], plain=True)
        raise ValueError('comando desconhecido ' + cmd)
    def seq_stop(s, stops):
        out = []; j0 = s.i; depth = 0; k = s.i
        while k < len(s.s):
            c = s.s[k]
            if c == '{': depth += 1
            elif c == '}':
                if depth == 0: break
                depth -= 1
            elif c in stops and depth == 0: break
            k += 1
        sub = P(s.s[s.i:k]); r = sub.seq(''); s.i = k; return r
    def seq(s, end):
        out = []
        while s.i < len(s.s) and s.peek() != end:
            c = s.peek()
            if c in '^_':
                s.i += 1; g = s.group(); base = out.pop() if out else mr(' ')
                if s.peek() and s.peek() in '^_' and s.peek() != c:
                    c2 = s.peek(); s.i += 1; g2 = s.group()
                    sub, sup = (g, g2) if c == '_' else (g2, g)
                    out.append(f'<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>')
                elif c == '^': out.append(f'<m:sSup><m:e>{base}</m:e><m:sup>{g}</m:sup></m:sSup>')
                else: out.append(f'<m:sSub><m:e>{base}</m:e><m:sub>{g}</m:sub></m:sSub>')
            elif c == '\\': out.append(s.atom_cmd())
            elif c == '{': s.i += 1; out.append(s.seq('}')); s.i += 1
            elif c == ' ': s.i += 1
            else:
                m = re.match(r'\d+(?:[.,]\d+)*', s.s[s.i:]) if c.isdigit() else None
                if m:
                    s.i += len(m.group(0)); out.append(mr(m.group(0), plain=True)); continue
                s.i += 1
                if c.isalpha(): out.append(mr(c))
                elif c == '-': out.append(mr('−', plain=True))
                else: out.append(mr(c, plain=True))
        return ''.join(out)

def omml(tex, display=False):
    x = '<m:oMath>' + P(tex).seq('') + '</m:oMath>'
    return x

def runs(text, size=21, bold=False):
    out = []
    text = text.replace('\\$', '\x00')
    for k, part in enumerate(re.split(r'(\$[^$]+\$)', text)):
        if not part: continue
        if part.startswith('$'): out.append(omml(part[1:-1])); continue
        for j, seg in enumerate(re.split(r'(\*\*[^*]+\*\*|\\it\{[^}]+\}|\\ul\{[^}]+\}|\^\{[^}]+\}|_\{[^}]+\})', part)):
            if not seg: continue
            b = bold; i = False; va = ''; u = False
            if seg.startswith('\\ul{'): seg = seg[4:-1]; u = True
            if seg.startswith('**') and seg.endswith('**') and len(seg) > 4: seg = seg[2:-2]; b = True
            if seg.startswith('\\it{') and seg.endswith('}'): seg = seg[4:-1]; i = True
            if seg.startswith('^{'): seg = seg[2:-1]; va = '<w:vertAlign w:val="superscript"/>'
            elif seg.startswith('_{'): seg = seg[2:-1]; va = '<w:vertAlign w:val="subscript"/>'
            if seg.startswith('**'): seg = seg[2:-2]; b = True
            elif seg.startswith('\\it{'): seg = seg[4:-1]; i = True
            rp = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>' + ('<w:b/>' if b else '') + ('<w:i/>' if i else '') + ('<w:u w:val="single"/>' if u else '') + va + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
            out.append(f'<w:r><w:rPr>{rp}</w:rPr><w:t xml:space="preserve">{escape(seg).replace(chr(0), '$')}</w:t></w:r>')
    return ''.join(out)

TAB = '<w:r><w:tab/></w:r>'
def table(rows, widths=None, center=False, size=18):
    n = len(rows[0]); W = 9638
    widths = widths or [1] * n; t = sum(widths); ws = [int(W * w / t) for w in widths]
    bd = ''.join(f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="808080"/>' for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
    x = f'<w:tbl><w:tblPr><w:tblW w:w="{W}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>' + ''.join(f'<w:gridCol w:w="{w}"/>' for w in ws) + '</w:tblGrid>'
    for ri, r in enumerate(rows):
        x += '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
        for ci, cell in enumerate(r):
            sh = '<w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/>' if ri == 0 else ''
            jc = 'center' if ri == 0 else ('both' if center == 'L' else ('center' if (center or ci > 0) else 'left'))
            x += f'<w:tc><w:tcPr><w:tcW w:w="{ws[ci]}" w:type="dxa"/>{sh}<w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:keepNext/><w:spacing w:before="20" w:after="20"/><w:jc w:val="{jc}"/></w:pPr>{runs(cell, size, bold=(ri == 0))}</w:p></w:tc>'
        x += '</w:tr>'
    return x + '</w:tbl><w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="160" w:lineRule="exact"/></w:pPr></w:p>'

def build(blocks, figs):
    from extract import para, img_para
    xs = []
    for k, (kind, c) in enumerate(blocks):
        last = k == len(blocks) - 1
        if kind == 'altimgs':
            rows = ''
            mw = max(figs[key][1][0] for _, key, _ in c)
            for L, key, wmax in c:
                uri, (w, h) = figs[key]; wpt = wmax * w / mw; hpt = h * wpt / w
                cell_l = f'<w:tc><w:tcPr><w:tcW w:w="397" w:type="dxa"/><w:vAlign w:val="top"/></w:tcPr><w:p><w:pPr><w:keepNext/><w:spacing w:before="0" w:after="0"/><w:jc w:val="left"/></w:pPr>{runs(L + ")")}</w:p></w:tc>'
                cell_r = f'<w:tc><w:tcPr><w:tcW w:w="9241" w:type="dxa"/><w:vAlign w:val="top"/></w:tcPr>{img_para(key, wpt, hpt).replace("<w:jc w:val=\"center\"/>", "<w:jc w:val=\"left\"/>")}</w:tc>'
                rows += f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{cell_l}{cell_r}</w:tr>'
            x = '<w:tbl><w:tblPr><w:tblW w:w="9638" w:type="dxa"/><w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid><w:gridCol w:w="397"/><w:gridCol w:w="9241"/></w:tblGrid>' + rows + '</w:tbl><w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="120" w:lineRule="exact"/></w:pPr></w:p>'
        elif kind == 'fig':
            key, wpt = c if isinstance(c, tuple) else (c, None)
            uri, (w, h) = figs[key]
            wpt = wpt or min(w * 72 / 300, 481.9); hpt = h * wpt / w
            x = img_para(key, wpt, hpt)
        elif kind == 'nl':
            num, t = c[0], c[1]; sz = c[2] if len(c) > 2 else 21
            ppr = '<w:pPr><w:keepLines/><w:tabs><w:tab w:val="right" w:pos="340"/><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="0" w:line="252" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/></w:pPr>'
            nr = f'<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">{num}</w:t></w:r>' if num else ''
            x = f'<w:p>{ppr}{TAB}{nr}{TAB}{runs(t, sz)}</w:p>'
        elif kind == 'cols':
            cols = c; W = 9638 // len(cols)
            def cell(lines):
                ps = ''.join(f'<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:after="0" w:line="252" w:lineRule="auto"/></w:pPr>{runs(l)}</w:p>' for l in lines)
                return f'<w:tc><w:tcPr><w:tcW w:w="{W}" w:type="dxa"/></w:tcPr>{ps}</w:tc>'
            nb = '<w:tblBorders>' + ''.join(f'<w:{e} w:val="nil"/>' for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')) + '</w:tblBorders>'
            x = f'<w:tbl><w:tblPr><w:tblW w:w="{W*len(cols)}" w:type="dxa"/>{nb}<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="340" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>' + ''.join(f'<w:gridCol w:w="{W}"/>' for _ in cols) + '</w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr>' + ''.join(cell(l) for l in cols) + '</w:tr></w:tbl><w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="120" w:lineRule="exact"/></w:pPr></w:p>'
        elif kind == 'tbl':
            x = table(*c) if isinstance(c, tuple) else table(c)
        elif kind == 'quadro':  # quadro de texto de uma célula, sem cabeçalho: ["quadro", ["linha 1", "linha 2", ...]]
            bd = ''.join(f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="808080"/>' for e in ('top', 'left', 'bottom', 'right'))
            ps = ''.join(f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="20" w:after="20"/><w:jc w:val="left"/></w:pPr>{runs(l, 19)}</w:p>' for l in c)
            x = f'<w:tbl><w:tblPr><w:tblW w:w="9638" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:left w:w="140" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid><w:gridCol w:w="9638"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="9638" w:type="dxa"/></w:tcPr>{ps}</w:tc></w:tr></w:tbl><w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="160" w:lineRule="exact"/></w:pPr></w:p>'
        elif kind == 'eq':
            x = para('cap', '<m:oMathPara>' + omml(c) + '</m:oMathPara>')
        elif kind == 'alt':
            letter, t = c.split(' ', 1) if ' ' in c else (c, '')
            x = para('alt', runs(letter.rstrip(')') + ')') + TAB + runs(t))
        elif kind == 'item':
            mk, t = c.split(' ', 1)
            x = para('item', runs(mk, bold=True) + TAB + runs(t))
        elif kind == 'ref': x = para('ref', runs(c, 17), size=17)
        elif kind == 'cap': x = para('cap', runs(c, 16), size=16)
        elif kind == 'ctr': x = para('cap', runs(c))
        elif kind == 'q': x = para('q', runs(c, 19), size=19)
        else: x = para(kind, runs(c))
        if last: x = x.replace('<w:keepNext/>', '')
        xs.append(x)
    return ''.join(xs)
