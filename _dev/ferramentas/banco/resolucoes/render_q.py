"""Renderiza questões (work/qx.json) em rv/q/<id>.jpg com o qtexto do site. Uso: render_q.py [ids]"""
import json,sys,io,http.server,threading
from PIL import Image
from playwright.sync_api import sync_playwright
B='/home/claude/res'; X=json.load(open(f'{B}/work/qx.json'))
ids=sys.argv[1:] or sorted(X)
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=f'{B}/rv',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
bad={}
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.4)
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html')
    for i in ids:
        r=pg.evaluate('fr=>rend(fr)',{'x':X[i]['x'],'img':X[i].get('img') or {}})
        if r.get('erro'): bad[i]=r; continue
        Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB').save(f'{B}/rv/q/{i}.jpg',quality=80)
    br.close()
print('ok',len(ids)-len(bad),'erros',bad)
