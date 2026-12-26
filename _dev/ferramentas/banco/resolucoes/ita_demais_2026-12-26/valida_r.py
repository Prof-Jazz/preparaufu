"""Valida e renderiza resoluções. Uso: python3 work/valida_r.py rev/res/res_NN.json [ids...]
Gera rv/r/<id>.jpg (resolução renderizada como no site) e aponta erros de montagem/LaTeX e regras."""
import json,sys,io,re,http.server,threading
sys.path.insert(0,'/home/claude/ita/work')
from rlib import build, blocos, imagens
from PIL import Image
from playwright.sync_api import sync_playwright
B='/home/claude/ita'
R=json.load(open(sys.argv[1])); ids=sys.argv[2:] or list(R)
S={}
import glob
for f in glob.glob(B+'/work/sel*.json'):S.update(json.load(open(f)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=f'{B}/rv',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
err={}
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.4)
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for i in ids:
        e=[];v=R[i]
        if v.get('resp')!=S[i]['g']: e.append(f"resp {v.get('resp')} difere do gabarito {S[i]['g']}")
        txt=json.dumps(v.get('r',[]),ensure_ascii=False)
        if re.search(r'distrator|[Pp]asso\s*\d|Etapa\s*\d|Passo\s+[IVX]',txt): e.append('usa "distrator" ou "Passo N"')
        try: x=build(blocos(v))
        except Exception as ex: err[i]=e+['montagem: %s'%ex]; continue
        r=pg.evaluate('fr=>rend(fr)',{'x':x,'img':imagens(v)})
        if r.get('erro'): e.append('render: %s'%r['erro'])
        else: Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB').save(f'{B}/rv/r/{i}.jpg',quality=82)
        if r.get('ov'): e.append('linha estourando a largura (equação longa demais?)')
        if e: err[i]=e
    br.close()
print('validadas',len(ids),'com problema',len(err))
for k,v in err.items(): print(k,v)
