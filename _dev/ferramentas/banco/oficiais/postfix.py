import json, glob, re
ROMS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
n = 0
for fn in glob.glob('/home/claude/docxq/*.json'):
    d = json.load(open(fn)); ch = False
    for k, v in d.items():
        if v.get('manual') or not isinstance(v.get('x'), str): continue
        x = v['x']
        mk = re.findall(r'<w:b/>[^<]*<w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr><w:t xml:space="preserve">((?:VI|IV|V|III|II|I)\.)</w:t>', x)
        if len(mk) >= 2 and len(set(mk)) == 1 and mk[0] == 'I.':
            it = iter(ROMS)
            x = re.sub(r'(<w:t xml:space="preserve">)I\.(</w:t>)', lambda m: m.group(1) + next(it) + '.' + m.group(2), x)
            v['x'] = x; ch = True; n += 1
    if ch: json.dump(d, open(fn, 'w'), separators=(',', ':'))
print('renumerados', n)
