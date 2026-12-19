"""Renderiza enunciado (x) e resolução (r) das inéditas extraídas em rv/q e rv/r. Uso: render.py q1.json q3.json"""
import json,sys,io,http.server,threading
from PIL import Image
from playwright.sync_api import sync_playwright
B='/home/claude/mat'
Q=[]
for f in sys.argv[1:]: Q+=json.load(open(f))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=f'{B}/rv',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
bad={}
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.4)
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for x in Q:
        k='%s-%02d-%02d'%(x['arq'],x['cap'],x['n'])
        for campo,pasta in (('x','q'),('r','r')):
            r=pg.evaluate('fr=>rend(fr)',{'x':x[campo],'img':x['img']})
            if r.get('erro'): bad[k+campo]=r['erro']; continue
            Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB').save(f'{B}/rv/{pasta}/{k}.jpg',quality=80)
    br.close()
print('ok',len(Q),'erros',bad)
