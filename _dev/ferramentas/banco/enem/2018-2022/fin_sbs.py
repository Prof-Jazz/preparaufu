import json,os,http.server,threading,sys
from PIL import Image
from playwright.sync_api import sync_playwright
F=json.load(open('work/final.json'));os.makedirs('rv/fin',exist_ok=True)
ids=sys.argv[1:] or sorted(F)
fora=set(json.load(open('work/fora.json')));ids=[i for i in ids if i not in fora]
if os.environ.get('PARTE'): a_,b_=map(int,os.environ['PARTE'].split('/'));ids=ids[a_::b_]
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/en2/rv',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);port=srv.server_address[1];threading.Thread(target=srv.serve_forever,daemon=True).start()
bad={}
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':680,'height':800});pg.goto(f'http://127.0.0.1:{port}/render.html')
    for qid in ids:
        r=pg.evaluate('fr=>rend(fr)',{'x':F[qid]['x'],'img':F[qid]['img']})
        if r.get('erro') or r.get('faltou') or r.get('ov') or r.get('desc'): bad[qid]=r
        pg.locator('#box').screenshot(path=f'/tmp/fin_l{os.getpid()}.png',timeout=60000)
        L=Image.open(f'/tmp/fin_l{os.getpid()}.png').convert('RGB');R=Image.open(f'orig/{qid}.jpg')
        h=max(L.height,R.height);c=Image.new('RGB',(L.width+R.width+30,h),'white');c.paste(L,(0,0));c.paste(R,(L.width+30,0))
        c.save(f'rv/fin/{qid}.jpg',quality=82)
    b.close()
print('problemas',json.dumps(bad,ensure_ascii=False)[:3000])
