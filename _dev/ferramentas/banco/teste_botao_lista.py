import json,threading,http.server
from playwright.sync_api import sync_playwright
src=open('_dev/ferramentas/teste_caneta.py').read()
ns={};exec(src[:src.index('BANCO=')].replace('import asyncio,json,sys\nfrom playwright.async_api import async_playwright',''),ns)
L=[{k:v for k,v in o.items() if k[0]!='_'} for o in json.load(open('/home/claude/termos/work/L.json'))]
Q=json.load(open('/home/claude/termos/work/Q.json'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
def data(r):
    u=r.request.url.split('/__data/')[1].split('?')[0]
    d=L if u=='tematicas.json' else [] if u.endswith('.json') and '/' not in u else Q if 'tem_LP' in u else None
    r.fulfill(body=json.dumps(d),content_type='application/json') if d is not None else r.fulfill(status=404,body='')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for nome,kw in(('pc',dict(viewport={'width':1280,'height':800})),('cel',dict(viewport={'width':390,'height':800},has_touch=True,is_mobile=True,device_scale_factor=2))):
        c=b.new_context(**kw);g=c.new_page()
        g.route('**/supabase*.min.js*',lambda r:r.fulfill(body=ns['MOCK']+ns['EXTRA'],content_type='application/javascript'))
        g.route('**/versao.txt*',lambda r:r.fulfill(body='0'));g.route('**/__data/**',data);g.route('**cdnjs**',lambda r:r.fulfill(body='',content_type='application/javascript'))
        g.add_init_script(ns['PRE']);g.on('pageerror',lambda e:print('ERR',e))
        g.goto(f'http://127.0.0.1:{srv.server_address[1]}/bancodequestoes/');g.wait_for_timeout(5000)
        if not g.locator('#viewQ .card').count():
            g.evaluate("()=>{const e=document.querySelector('#fBusca');e.value='a';e.dispatchEvent(new Event('input',{bubbles:true}))}");g.wait_for_timeout(2500)
        q=g.locator('#viewQ .card').first;bt=q.locator('[data-a=add]')
        clica=lambda:(bt.tap() if nome=='cel' else bt.click(),g.wait_for_timeout(300))
        est=lambda:(bt.inner_text(),bt.evaluate("b=>[getComputedStyle(b).backgroundColor,b.closest('.ferr')?1:0,b.previousElementSibling.dataset.f]"),g.evaluate('cart.length'))
        print(nome,g.locator('#viewQ .card').count(),est());clica();print(est())
        q.scroll_into_view_if_needed();g.evaluate("document.querySelector('#viewQ .card').scrollIntoView()");g.evaluate('scrollBy(0,-90)');g.wait_for_timeout(400);g.screenshot(path=f'/tmp/b_{nome}.png')
        g.evaluate('render(false)');g.wait_for_timeout(500);print('apos render',est());clica();print(est(),q.evaluate("c=>c.classList.contains('on')"),g.evaluate("document.documentElement.scrollWidth-innerWidth"))
