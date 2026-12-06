"""Shim para o mathx.build: mesmos tipos de parágrafo do extrator FUVEST (padrão UFU)."""
def para(kind, runs, keep=True, size=21):
    keepx = '<w:keepNext/><w:keepLines/>' if keep else '<w:keepLines/>'
    P = {
        'alt': f'{keepx}<w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="397" w:hanging="397"/><w:jc w:val="both"/>',
        'item': f'{keepx}<w:tabs><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:after="80"/><w:ind w:left="567" w:hanging="454"/><w:jc w:val="both"/>',
        'ref': f'{keepx}<w:spacing w:before="40" w:after="140"/><w:jc w:val="right"/>',
        'cap': f'{keepx}<w:spacing w:after="120"/><w:jc w:val="center"/>',
        'img': f'{keepx}<w:spacing w:before="60" w:after="40"/><w:jc w:val="center"/>',
        'q': f'{keepx}<w:spacing w:after="60"/><w:ind w:left="1134"/><w:jc w:val="both"/>',
        'v': f'{keepx}<w:spacing w:after="0"/><w:ind w:left="567"/>',
        'pi': f'{keepx}<w:spacing w:after="100"/><w:ind w:firstLine="567"/><w:jc w:val="both"/>',
        'p': f'{keepx}<w:spacing w:after="100"/><w:jc w:val="both"/>',
        'pl': f'{keepx}<w:spacing w:after="0"/><w:jc w:val="left"/>',
    }.get(kind) or f'{keepx}<w:spacing w:after="100"/><w:jc w:val="both"/>'
    rpr = f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    body = runs.replace('</w:rPr><w:t', rpr + '</w:rPr><w:t') if '<w:sz ' not in runs else runs
    return f'<w:p><w:pPr>{P}</w:pPr>{body}</w:p>'

def img_para(key, wpt, hpt):
    cx = int(wpt * 12700 * 4 / 3 * 1.0); cy = int(hpt * 12700 * 4 / 3 * 1.0)
    # wpt em pt; folha de 642 px; 1 pt = 4/3 px; EMU = px * 9525
    cx = int(wpt * 4 / 3 * 9525); cy = int(hpt * 4 / 3 * 9525)
    return para('img', f'{{{{IMG:{key}:{cx}:{cy}}}}}')
