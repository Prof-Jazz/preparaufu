"""Valida respostas da revisão: monta os blocos e mostra como vai ficar no site.
Uso: python3 /home/claude/enem/rev/valida.py <res.json> [id ...]
Gera /home/claude/enem/rv/chk/<id>.jpg (ESQUERDA = como ficou com os seus blocos; DIREITA = original). Erros de LaTeX aparecem no terminal."""
import json, sys, os, http.server, threading, functools
sys.path.insert(0, '/home/claude/enem/rev/lib'); sys.path.insert(0, '/home/claude/enem/tools')
import mathx, pymupdf as f
from PIL import Image
from aplica_lib import stack, crop_px, size, PDF, norm_blocks, monta, ano_de
from playwright.sync_api import sync_playwright
os.makedirs('/home/claude/enem/rv/chk', exist_ok=True)
res = json.load(open(sys.argv[1])); ids = sys.argv[2:] or [k for k, v in res.items() if v != 'ok']
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory='/home/claude/enem/rv')
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory='/home/claude/enem/rv', **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
docs = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 680, 'height': 800})
    pg.goto(f'http://127.0.0.1:{port}/render.html')
    for qid in ids:
        r = res[qid]
        if r == 'ok': continue
        if not isinstance(r, dict): continue
        ano = ano_de(qid); n = str(int(qid.split('_')[1]))
        Qa = json.load(open(f'/home/claude/enem/work/q{ano}.json'))
        d = docs.setdefault(ano, f.open(f'/home/claude/enem/pdf/{PDF[ano]}.pdf'))
        try:
            x, imgs = monta(Qa[n], r, d)
        except Exception as e:
            print(qid, 'ERRO:', repr(e)[:300]); continue
        out = pg.evaluate('fr=>rend(fr)', {'x': x, 'img': imgs})
        if out.get('erro'): print(qid, 'ERRO XML', out); continue
        pg.locator('#box').screenshot(path=f'/tmp/chk_l_{os.getpid()}.png')
        L = Image.open(f'/tmp/chk_l_{os.getpid()}.png').convert('RGB'); Ro = Image.open(f'/home/claude/enem/orig/{qid}.jpg')
        h = max(L.height, Ro.height); c = Image.new('RGB', (L.width + Ro.width + 30, h), 'white'); c.paste(L, (0, 0)); c.paste(Ro, (L.width + 30, 0))
        c.save(f'/home/claude/enem/rv/chk/{qid}.jpg', quality=85); print(qid, 'ok ->', f'/home/claude/enem/rv/chk/{qid}.jpg')
    b.close()
srv.shutdown()
