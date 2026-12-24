import os
"""Imagens lado a lado para revisão: ESQUERDA = versão em texto (qtexto), DIREITA = recorte da prova.
Também grava as figuras recortadas em figs/<id>_fN.png e o original em orig/<id>.jpg.
Uso: sbs.py <ano> <pdf>"""
import json,sys,os,io,base64,http.server,threading,functools
import pymupdf as f
from PIL import Image
from playwright.sync_api import sync_playwright
prova=sys.argv[1];pref=sys.argv[3];d=f.open(sys.argv[2]);Q=json.load(open(f'/home/claude/en2/work/q{prova}.json'))
for k in ('/home/claude/en2/rv/sbs','figs','orig'): os.makedirs(k,exist_ok=True)
class HQ(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
H=functools.partial(HQ,directory='/home/claude/en2/rv')
class S(http.server.ThreadingHTTPServer): pass
srv=S(('127.0.0.1',0),lambda *a,**k: H(*a,**k));port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
def orig(n):
    ims=[]
    for k,r in sorted(Q[n]['reg'].items(),key=lambda a:(int(a[0].split('|')[0]),a[0].split('|')[1])):
        pi=int(k.split('|')[0]);R=f.Rect(r)+(-6,-4,6,4)
        pm=d[pi].get_pixmap(clip=R,dpi=150);ims.append(Image.frombytes('RGB',(pm.width,pm.height),pm.samples))
    w=max(i.width for i in ims);h=sum(i.height for i in ims)+12*(len(ims)-1)
    c=Image.new('RGB',(w,h),'white');y=0
    for i in ims: c.paste(i,(0,y));y+=i.height+12
    return c
import logging
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':680,'height':800})
    pg.goto(f'http://127.0.0.1:{port}/render.html')
    for n in (sys.argv[4].split(',') if len(sys.argv)>4 else sorted(Q,key=int)):
        qid=f'{pref}_{int(n):02d}'
        if os.path.exists(f'/home/claude/en2/rv/sbs/{qid}.jpg') and os.environ.get('RESUME'): continue
        for tent in range(3):
            try:
                pg.evaluate('fr=>rend(fr)',{'x':Q[n]['x'],'img':Q[n]['img']})
                pg.locator('#box').screenshot(path=f'/tmp/l{os.getpid()}.png',timeout=12000);break
            except Exception as e:
                print('REPETE',qid,str(e)[:40]);b.close();b=p.chromium.launch();pg=b.new_page(viewport={'width':680,'height':800});pg.goto(f'http://127.0.0.1:{port}/render.html')
        else: print('FALHA',qid);continue
        L=Image.open(f'/tmp/l{os.getpid()}.png').convert('RGB');R=orig(n);R.save(f'/home/claude/en2/orig/{qid}.jpg',quality=88)
        h=max(L.height,R.height);c=Image.new('RGB',(L.width+R.width+30,h),'white');c.paste(L,(0,0));c.paste(R,(L.width+30,0))
        for x in range(L.width+12,L.width+16):
            for y in range(h): c.putpixel((x,y),(200,0,0))
        c.save(f'/home/claude/en2/rv/sbs/{qid}.jpg',quality=85)
        for j,(k,u) in enumerate(Q[n]['img'].items()):
            im=Image.open(io.BytesIO(base64.b64decode(u.split(',',1)[1])));ext='png' if u.startswith('data:image/png') else 'jpg'
            im.convert('RGB').save(f'/home/claude/en2/figs/{qid}_{k}.{ext}')
    b.close()
srv.shutdown();print(prova,'ok')
