"""Gera a saída FUVEST 2027: out/fuvest2027.json (anexar ao fuvest.json do bucket), out/docx/fuv<ano>_<DISC>.json e out/q/<id>.jpg (print feito com o qtexto do site).
Usa work/final.json (texto revisado), work/cls_final.json (classificação final) e work/gab.json (gabarito oficial da UNICAMP; N = anulada, sem alteração).
Uso: python3 work/gera_saida.py [--sem-prints]"""
import json, os, re, sys, http.server, threading, io
from PIL import Image
B = '/home/claude/f27'
F = json.load(open(f'{B}/work/final.json')); C = json.load(open(f'{B}/work/cls_final.json')); G = json.load(open(f'{B}/work/gab.json'))
SIG = {'Biologia': 'BIO', 'Filosofia': 'FIL', 'Física': 'FIS', 'Geografia': 'GEO', 'História': 'HIS', 'Inglês': 'ING', 'Literatura': 'LIT',
       'Língua Portuguesa': 'LP', 'Matemática': 'MAT', 'Química': 'QUI', 'Sociologia': 'SOC', 'Artes': 'ART'}
os.makedirs(f'{B}/out/docx', exist_ok=True); os.makedirs(f'{B}/out/q', exist_ok=True)
def texto(x):
    t = re.sub(r'\{\{IMG:[^}]+\}\}', ' ', x); t = re.sub(r'<w:tab/>', ' ', t); t = re.sub(r'</w:p>', ' ', t)
    t = re.sub(r'<[^>]+>', '', t).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('\xad', '')
    return re.sub(r'\s+', ' ', t).strip()
out = []; pac = {}
for qid in sorted(F):
    if G[qid.split('_')[0]][str(int(qid.split('_')[1]))] == 'N': continue  # FUVEST: anuladas ficam de fora
    k_ = qid.split('_')[0]; ano = k_[1:]; n = int(qid.split('_')[1]); bc = k_[0]
    c = C[qid]; d = c['d']
    b = f'fuv{ano}_{SIG[d]}'
    out.append(dict(i=qid, a=int(ano), p=k_, c='V1', q=n, d=d, t=c['t'], s=c['s'], n=c['n'],
                    g=G[k_][str(n)], k=0, kt='', x=texto(F[qid]['x']), b=b, bc=bc, na=5))
    pac.setdefault(b, {})[qid] = dict(x=F[qid]['x'], img=F[qid]['img'], m=False, manual=bool(F[qid].get('manual')))
json.dump(out, open(f'{B}/out/fuvest2027.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for b, v in pac.items(): json.dump(v, open(f'{B}/out/docx/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('questões', len(out), 'pacotes', len(pac))
if '--sem-prints' in sys.argv: sys.exit()
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=f'{B}/rv', **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
ids = [a for a in sys.argv[1:] if not a.startswith('--')] or [o['i'] for o in out]
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': 680, 'height': 800}, device_scale_factor=1.5)
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for qid in ids:
        pg.evaluate('fr=>rend(fr)', {'x': F[qid]['x'], 'img': F[qid]['img']})
        png = pg.locator('#box').screenshot()
        Image.open(io.BytesIO(png)).convert('RGB').save(f'{B}/out/q/{qid}.jpg', quality=82)
    br.close()
print('prints', len(ids))
