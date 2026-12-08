"""Alternativas formadas por versos: monta cada verso em linha própria, copiando o texto do PDF (sem redigitar),
com sublinhado/itálico/negrito por caractere. Uso: alt_wml(doc, reg) -> WML das 5 alternativas."""
import re, pymupdf as f
from xml.sax.saxutils import escape
def _runs(chars):
    out = []
    for ch in chars:
        key = (ch['b'], ch['i'], ch['u'])
        if out and out[-1][0] == key: out[-1][1].append(ch['c'])
        else: out.append([key, [ch['c']]])
    x = ''
    for (b, i, u), cs in out:
        t = ''.join(cs)
        if not t: continue
        rp = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>' + ('<w:b/>' if b else '') + ('<w:u w:val="single"/>' if u else '') + ('<w:i/>' if i else '') + '<w:sz w:val="21"/><w:szCs w:val="21"/>'
        x += '<w:r><w:rPr>' + rp + '</w:rPr>' + '<w:tab/>'.join(f'<w:t xml:space="preserve">{escape(z)}</w:t>' for z in t.split('\t')) + '</w:r>'
    return x
def alt_wml(d, reg):
    L = []
    for k, r in sorted(reg.items(), key=lambda a: (int(a[0].split('|')[0]), a[0].split('|')[1])):
        pi = int(k.split('|')[0]); R = f.Rect(r); pg = d[pi]
        uls = [dr['rect'] for dr in pg.get_drawings() if dr['rect'].height < 2 and dr['rect'].width < 200 and R.intersects(dr['rect'] + (0, -2, 0, 2))]
        for b in pg.get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                lb = f.Rect(l['bbox'])
                if not R.contains(lb.irect.rect if False else (lb + (1, 1, -1, -1))): continue
                chars = []
                for s in l['spans']:
                    bold = bool(s['flags'] & 16) or 'Bold' in s['font']; ital = bool(s['flags'] & 2) or 'Italic' in s['font']
                    for c in s['chars']:
                        cr = f.Rect(c['bbox']); cx = (cr.x0 + cr.x1) / 2
                        u = any(ul.x0 - 0.5 <= cx <= ul.x1 + 0.5 and 0 <= ul.y0 - s['origin'][1] < 4.5 for ul in uls)
                        ch = c['c'].replace('\xad', '').replace(' ', ' ').replace(' ', ' ')
                        chars.append(dict(c=ch, b=bold, i=ital, u=u and ch.strip() != ''))
                L.append((lb, chars))
    # do "(A)" até o fim
    i0 = next(i for i, (lb, cs) in enumerate(L) if ''.join(c['c'] for c in cs).lstrip().startswith('(A)'))
    xml = '<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr></w:p>'; first = True
    for lb, cs in L[i0:]:
        t = ''.join(c['c'] for c in cs)
        m = re.match(r'\s*\(([A-E])\)\s*', t)
        while cs and cs[-1]['c'] == ' ': cs = cs[:-1]
        if m:
            cs = [dict(c=m.group(1) + ')\t', b=False, i=False, u=False)] + cs[m.end():]
            ppr = '<w:keepNext/><w:keepLines/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:before="' + ('0' if first else '80') + '" w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="left"/>'
            first = False
        else:
            while cs and cs[0]['c'] in ' \t': cs = cs[1:]
            ppr = '<w:keepNext/><w:keepLines/><w:spacing w:after="0"/><w:ind w:left="397"/><w:jc w:val="left"/>'
        xml += f'<w:p><w:pPr>{ppr}</w:pPr>{_runs(cs)}</w:p>'
    return xml
