"""Resoluções das 8 questões da lista que já estavam no banco (só o campo r)."""
import re,json,io,threading,http.server,os
s=open('monta.py').read();exec(s[:s.index("Q={};L=[];R={}")])
R={}
for b in open('r8.txt').read().split('## ')[1:]:
    ls=b.strip().split('\n');i,g=ls[0].split();r=ls[1:]+[f'Resposta: alternativa {g}.']
    R[i]=''.join(f'<w:p><w:pPr><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="{"center" if l.startswith("[ctr] ") else "both"}"/></w:pPr>{runs(l.replace("[ctr] ",""))}</w:p>' for l in r)
json.dump(R,open('R8.json','w'),ensure_ascii=False)
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=B+'rv',**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=br.new_page(viewport={'width':680,'height':800},device_scale_factor=1.5);pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/render.html');im=[]
    for i,v in R.items():
        r=pg.evaluate('fr=>rend(fr)',{'x':v,'img':{}});assert not r.get('erro'),r
        im.append(Image.open(io.BytesIO(pg.locator('#box').screenshot())).convert('RGB'))
    br.close()
W=1026;c=[im[:4],im[4:]];S=Image.new('RGB',(W*2,max(sum(x.height+8 for x in q) for q in c)),'#888')
for x,q in enumerate(c):
    y=0
    for z in q:S.paste(z,(x*W,y));y+=z.height+8
S.thumbnail((2000,2000));S.save('/home/claude/fung/rv/r8.png');print(len(R))
