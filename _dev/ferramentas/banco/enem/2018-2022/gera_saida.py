"""Gera a saída ENEM para o bucket: out/enem.json, out/docx/enm<prova>_<DISC>.json e out/q/<id>.jpg (print com o qtexto do site).
Usa work/final.json (texto revisado), work/cls_final.json (classificação final: d,t,s,n), work/gab_ids.json (gabarito oficial; N = anulada, fica fora)
e work/nivel_inep.json (habilidade e parâmetro b do Inep).
Uso: python3 tools/gera_saida.py [--sem-prints] [ids...]"""
import json, os, re, sys, http.server, threading, io
from PIL import Image
B = '/home/claude/en2'
F = json.load(open(f'{B}/work/final.json')); C = json.load(open(f'{B}/work/cls_final.json')); G = json.load(open(f'{B}/work/gab_ids.json'))
FORA = set(json.load(open(f'{B}/work/fora.json')))  # anuladas e repetidas
NV = json.load(open(f'{B}/work/nivel_inep.json'))
SIG = {'Biologia': 'BIO', 'Filosofia': 'FIL', 'Física': 'FIS', 'Geografia': 'GEO', 'História': 'HIS', 'Inglês': 'ING', 'Espanhol': 'ESP', 'Literatura': 'LIT',
       'Língua Portuguesa': 'LP', 'Matemática': 'MAT', 'Química': 'QUI', 'Sociologia': 'SOC', 'Artes': 'ART'}
os.makedirs(f'{B}/out/docx', exist_ok=True); os.makedirs(f'{B}/out/q', exist_ok=True)
def texto(x):
    t = re.sub(r'\{\{IMG:[^}]+\}\}', ' ', x); t = re.sub(r'<w:tab/>', ' ', t); t = re.sub(r'</w:p>', ' ', t)
    t = re.sub(r'<[^>]+>', '', t).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('\xad', '')
    return re.sub(r'\s+', ' ', t).strip()
out = []; pac = {}
for qid in sorted(F, key=lambda k: (k.split('_')[0], int(k.split('_')[1]) % 200 if int(k.split('_')[1]) > 200 else int(k.split('_')[1]), int(k.split('_')[1]) > 200)):
    p = qid.split('_')[0]; n = int(qid.split('_')[1])
    g = G[qid]
    if g == 'N' or qid in FORA: continue
    c = C[qid]; d = c['d']
    b = f'enm{p}_{SIG[d]}'
    nv = NV.get(qid, {})
    o = dict(i=qid, a=int(p[1:]), p=p, c='', q=n, d=d, t=c['t'], s=c['s'], n=c['n'], g=g, k=0, kt='', x=texto(F[qid]['x']), b=b, bc=p[0], na=5)
    if nv.get('h'): o['h'] = int(nv['h'])
    if nv.get('b') is not None: o['tri'] = nv['b']
    out.append(o)
    pac.setdefault(b, {})[qid] = dict(x=F[qid]['x'], img=F[qid]['img'], m=False, manual=bool(F[qid].get('manual')))
ANT = json.load(open('/home/claude/enem/out/enem.json')); ids_ = {o['i'] for o in out}
json.dump(out, open(f'{B}/out/enem_novas.json', 'w'), ensure_ascii=False)
json.dump([o for o in ANT if o['i'] not in ids_] + out, open(f'{B}/out/enem.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for b, v in pac.items(): json.dump(v, open(f'{B}/out/docx/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('questões', len(out), 'pacotes', len(pac))
if '--sem-prints' in sys.argv: sys.exit()
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=f'{B}/rv', **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
ids = [a for a in sys.argv[1:] if not a.startswith('--')] or [o['i'] for o in out]
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_page(viewport={'width': 680, 'height': 800}, device_scale_factor=1.5)
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    if os.environ.get('PARTE'): a_, b_ = map(int, os.environ['PARTE'].split('/')); ids = ids[a_::b_]
    for qid in ids:
        if os.environ.get('RESUME') and os.path.exists(f'{B}/out/q/{qid}.jpg'): continue
        pg.evaluate('fr=>rend(fr)', {'x': F[qid]['x'], 'img': F[qid]['img']})
        png = pg.locator('#box').screenshot(timeout=60000)
        Image.open(io.BytesIO(png)).convert('RGB').save(f'{B}/out/q/{qid}.jpg', quality=82)
    br.close()
print('prints', len(ids))
