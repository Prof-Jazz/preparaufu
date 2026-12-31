import json,re,threading,http.server,functools
from playwright.sync_api import sync_playwright
R='/home/claude/preparaufu'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),functools.partial(H,directory=R));threading.Thread(target=sv.serve_forever,daemon=True).start()
mock=open(R+'/_dev/ferramentas/mock_supabase.js').read()
C=[dict(id='c%d'%i,titulo=t,ordem=i,criado='2026',turmas=[],descricao='Descrição curta',capa=None) for i,t in enumerate(['NIVELANDO','CURSO DE MATEMÁTICA','AO VIVO','FÍSICA','HISTÓRIA','BIOLOGIA'],1)]
A=[dict(id='a%d'%i,curso='c2',modulo='Conjuntos' if i<3 else 'Funções' if i<19 else 'Sequências' if i<21 else 'Financeira',titulo='Aula %02d - Tema'%i,video='ITChGLKgi3A',ordem=i,criado='2026') for i in range(1,23)]
init="""window.__EMAIL=%s;window.__RPC={minhas_areas:{turma:true},va_alertas:{n:0},va_ordenar:null};"""
data="Object.assign(window.__DB,{va_cursos:%s,va_aulas:%s,va_feito:[]});(()=>{const o=supabase.createClient;supabase.createClient=()=>{const c=o(),r=c.rpc;c.rpc=async(n,a)=>{if(n==='va_ordenar'){(window.__G=window.__G||[]).push(a);if(window.__ERRO)return{error:{message:'rede'}};return{data:null}}return r(n,a)};return c}})();"%(json.dumps(C),json.dumps(A))
CUR="[...document.querySelectorAll('.cc[data-id]')].map(x=>x.dataset.id).join()"
MODS="[...document.querySelectorAll('#mods>.mod')].map(m=>m.dataset.k+':'+[...m.querySelectorAll('.ac')].map(a=>a.dataset.id).join(' ')).join(' | ')"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def nova(email='jesrrael.santos@gmail.com',w=1400,h=900,**k):
        c=b.new_context(viewport=dict(width=w,height=h),**k);pg=c.new_page();pg.er=[];pg.on('pageerror',lambda e:pg.er.append(str(e)[:200]))
        c.route('**/versao.txt*',lambda r:r.fulfill(body='0'));c.route(re.compile('supabase-2'),lambda r:r.fulfill(body=mock+data,content_type='application/javascript'))
        c.route(re.compile('ytimg|googleapis|gstatic'),lambda r:r.abort())
        pg.add_init_script(init%json.dumps(email));pg.goto('http://127.0.0.1:8766/minhasaulas/');pg.wait_for_timeout(1500);return pg
    def cen(pg,s):
        x=pg.query_selector(s).bounding_box();return x['x']+x['width']/2,x['y']+x['height']/2
    def arr(pg,s,t,shot=None,fy=0,solta=True):
        a=cen(pg,s);d=cen(pg,t);pg.mouse.move(*a);pg.mouse.down();pg.mouse.move(a[0]+10,a[1]+5);pg.wait_for_timeout(80)
        d=cen(pg,t);pg.mouse.move(d[0],d[1]+fy,steps=12);pg.wait_for_timeout(120)
        if shot:pg.screenshot(path=shot)
        if solta:pg.mouse.up();pg.wait_for_timeout(250)
    G="JSON.stringify((window.__G||[]).slice(-1)[0])"
    pg=nova();print('inicio',pg.evaluate(CUR));pg.screenshot(path='/tmp/a0.png')
    arr(pg,'.cc[data-id=c6] .cv','.cc[data-id=c2] .cv','/tmp/a1.png');print('c6->2',pg.evaluate(CUR),'hash',pg.evaluate('location.hash'),pg.evaluate(G))
    pg.click('.arr-av button');pg.wait_for_timeout(200);print('desfazer',pg.evaluate(CUR),pg.evaluate(G))
    pg.evaluate("document.querySelector('.cc[data-id=c6] .arr').focus()");pg.keyboard.press('ArrowRight');pg.wait_for_timeout(150);print('teclado',pg.evaluate(CUR),pg.evaluate("document.activeElement.closest('.cc').dataset.id"))
    pg.click('.cc[data-id=c2] .cv');pg.wait_for_timeout(400);print('clique abre',pg.evaluate('location.hash'));print(pg.evaluate(MODS));pg.screenshot(path='/tmp/a2.png')
    arr(pg,'.ac[data-id=a1] .th','.ac[data-id=a2] .th');print('aula 1<->2',pg.evaluate(MODS)[:40],pg.evaluate('location.hash'),pg.evaluate("document.querySelector('.ac small').textContent"))
    arr(pg,'.ac[data-id=a4] .th','.ac[data-id=a2] .th','/tmp/a3.png');print('a4 p/ Conjuntos',pg.evaluate(MODS)[:60],pg.evaluate(G)[:150])
    # grupos: último para o topo
    pg.evaluate("document.querySelector('#mods>.mod:last-child').scrollIntoView({block:'center'})");pg.wait_for_timeout(200)
    a=cen(pg,'#mods>.mod:last-child .gn');pg.mouse.move(*a);pg.mouse.down();pg.mouse.move(a[0]+8,a[1]);pg.wait_for_timeout(150);pg.screenshot(path='/tmp/a4.png')
    print('grupo parado',pg.evaluate("[...document.querySelectorAll('#mods>.mod')].map(m=>m.dataset.k).join()"))
    q=cen(pg,'#mods>.mod:first-child');pg.mouse.move(a[0],q[1]-15,steps=10);pg.wait_for_timeout(150);pg.screenshot(path='/tmp/a5.png');pg.mouse.up();pg.wait_for_timeout(300);print('grupo topo',pg.evaluate(MODS)[:90])
    # primeiro para o fim
    pg.evaluate("scrollTo(0,0)");a=cen(pg,'#mods>.mod:first-child .gn');pg.mouse.move(*a);pg.mouse.down();pg.mouse.move(a[0]+8,a[1]);pg.wait_for_timeout(150);print('parado',pg.evaluate("[...document.querySelectorAll('#mods>.mod')].map(m=>m.dataset.k).join()"))
    q=cen(pg,'#mods>.mod:last-child');pg.mouse.move(a[0],q[1]+12,steps=10);pg.wait_for_timeout(150);pg.mouse.up();pg.wait_for_timeout(300);print('fim',pg.evaluate("[...document.querySelectorAll('#mods>.mod')].map(m=>m.dataset.k).join()"))
    # esc
    pg.evaluate("scrollTo(0,0)");m0=pg.evaluate(MODS);n=pg.evaluate('__G.length');arr(pg,'.ac[data-id=a2] .th','.ac[data-id=a1] .th',solta=False);pg.keyboard.press('Escape');pg.mouse.up();pg.wait_for_timeout(200);print('esc ok',m0==pg.evaluate(MODS),n==pg.evaluate('__G.length'))
    # grupo fechado abre/fecha com clique e permanece fechado
    pg.click('#mods>.mod:first-child .gn');print('clique fecha',pg.evaluate("document.querySelector('#mods>.mod').open"))
    # renomear ainda funciona
    pg.click('#mods>.mod:first-child .gren');print('renomear',pg.query_selector('.gin') is not None);pg.click('.gno')
    # editar
    pg.evaluate("document.querySelector('.ac').scrollIntoView({block:'center'})");pg.click('.ac[data-id=a1] .ed');pg.wait_for_timeout(200);print('editar',pg.query_selector('.dlg') is not None);pg.click('.dlg .x')
    pg.evaluate("__ERRO=1");arr(pg,'.ac[data-id=a1] .th','.ac[data-id=a2] .th');print('erro',pg.inner_text('.dlg p'));print('erros js',pg.er)
    al=nova('aluno@x.com');print('aluno: alças',al.evaluate("document.querySelectorAll('.arr').length"),al.er)
    # toque
    t=nova(w=390,h=800,has_touch=True,is_mobile=True);cd=t.context.new_cdp_session(t);print('cel largura extra',t.evaluate('document.documentElement.scrollWidth-innerWidth'));t.evaluate("document.querySelector('.cc').scrollIntoView()");t.wait_for_timeout(200)
    a=cen(t,'.cc[data-id=c6] .arr');f=lambda ty,x=0,y=0:cd.send('Input.dispatchTouchEvent',dict(type=ty,touchPoints=[] if ty=='touchEnd' else [dict(x=x,y=y)]))
    f('touchStart',*a)
    for i in range(1,30):f('touchMove',a[0],a[1]+i*22);t.wait_for_timeout(16)
    t.wait_for_timeout(300);t.screenshot(path='/tmp/a6.png');f('touchEnd');t.wait_for_timeout(300);print('toque',t.evaluate(CUR),t.er)
    t.evaluate("location.hash='c/c2'");t.wait_for_timeout(500);t.screenshot(path='/tmp/a7.png');print('cel extra',t.evaluate('document.documentElement.scrollWidth-innerWidth'))
    b.close()
