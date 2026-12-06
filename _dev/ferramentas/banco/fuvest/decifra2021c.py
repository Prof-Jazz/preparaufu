import pymupdf as f, json, subprocess, collections, re, os
d = f.open('pdf/fuvest2021_1fase_prova.pdf'); DPI = 300; K = DPI / 72
OUT = {}; STAT = {}
for pi in range(len(d)):
    p = d[pi]; png = f'ocr/p{pi:02d}.png'; H = p.rect.height
    bf = f'ocr/p{pi:02d}'
    if not os.path.exists(bf + '.box'):
        subprocess.run(['tesseract', png, bf, '-l', 'por', '--psm', '3', 'makebox'], capture_output=True)
    ob = []
    for ln in open(bf + '.box', encoding='utf-8'):
        parts = ln.rstrip('\n').rsplit(' ', 5)
        if len(parts) < 6: continue
        c, x0, y0, x1, y1, _ = parts
        Hpx = H * K
        ob.append((c, f.Rect(int(x0) / K, (Hpx - int(y1)) / K, int(x1) / K, (Hpx - int(y0)) / K)))
    # índice espacial simples
    grid = collections.defaultdict(list)
    for c, r in ob: grid[(int(r.y0 // 20), int(r.x0 // 20))].append((c, r))
    votes = collections.defaultdict(collections.Counter); chars = []
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not re.fullmatch(r'T\d+', s['font']): continue
                for ch in s['chars']:
                    if ch['c'] == ' ': continue
                    r = f.Rect(ch['bbox']); chars.append((s['font'], ch['c']))
                    best = None; ba = 0
                    for gy in range(int(r.y0 // 20) - 1, int(r.y0 // 20) + 2):
                        for gx in range(int(r.x0 // 20) - 1, int(r.x0 // 20) + 2):
                            for c, orr in grid.get((gy, gx), []):
                                a = (orr & r).get_area() if orr.intersects(r) else 0
                                if a > ba: ba, best = a, (c, orr)
                    if best and ba > 0.4 * min(r.get_area(), best[1].get_area()) and len(best[0]) == 1:
                        votes[(s['font'], ch['c'])][best[0]] += 1
    m = {}
    for k, v in votes.items():
        top = v.most_common(2); m[k] = top[0][0]
    cov = sum(1 for k in chars if k in m)
    OUT[pi] = {f'{a}|{b}': v for (a, b), v in m.items()}
    STAT[pi] = (cov, len(chars))
    print(pi, cov, '/', len(chars), flush=True)
json.dump(OUT, open('work/mapa2021.json', 'w'), ensure_ascii=False)
