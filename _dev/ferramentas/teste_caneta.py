# Teste do desenho no Banco (tablet). Uso: python3 -m http.server 8765 na raiz do repo; python3 _dev/ferramentas/teste_caneta.py pen|touch
# Precisa de banco.json local (/home/claude/banco_dados/banco.json) e pacotes docx em /home/claude/docxq/ (baixe do bucket "banco"); ajuste os caminhos abaixo.
import asyncio,json,sys
from playwright.async_api import async_playwright
MOCK=open('/home/claude/preparaufu/_dev/ferramentas/mock_supabase.js').read()
EXTRA="""
(function(){const c0=window.supabase.createClient;window.supabase.createClient=function(){const c=c0.apply(this,arguments);
 c.storage={from:()=>({download:async p=>{const r=await fetch('/__data/'+p);if(!r.ok)return {data:null,error:{message:'nf'}};return {data:await r.blob(),error:null};},
   createSignedUrls:async ps=>({data:ps.map(p=>({path:p,signedUrl:'/__data/'+p})),error:null}),createSignedUrl:async p=>({data:{signedUrl:'/__data/'+p},error:null})})};return c;};})();
window.__DB.banco_resp=[];window.__DB.banco_anot=[];window.__DB.caderno_erros=[];window.__DB.banco_erros=[];
"""
PRE="window.__EMAIL='aluno@x.com';window.__RPC={is_allowed:true,is_assessoria:true,minhas_areas:{turma:true,mentoria:false},meu_papel:'aluno',is_staff:false,is_admin:false,meus_recursos:[],banco_erros_alertas:null,va_alertas:null,atend_alertas:[]};"
BANCO=open('/home/claude/banco_dados/banco.json','rb').read()
async def data(route):
    u=route.request.url.split('/__data/')[1].split('?')[0]
    if u=='banco.json': return await route.fulfill(body=BANCO,content_type='application/json')
    if u in('ineditas.json','antigas.json'): return await route.fulfill(body='[]',content_type='application/json')
    if u.startswith('docx/'):
        try: return await route.fulfill(body=open('/home/claude/docxq/'+u[5:],'rb').read(),content_type='application/json')
        except Exception: pass
    await route.fulfill(status=404,body='')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(**p.devices['Galaxy Tab S4 landscape'])
        pg=await ctx.new_page()
        await pg.route('**/supabase*.min.js',lambda r: r.fulfill(body=MOCK+EXTRA,content_type='application/javascript'))
        await pg.route('**/versao.txt*',lambda r: r.fulfill(body='0'))
        await pg.route('**/__data/**',data)
        await pg.route('**cdnjs**',lambda r: r.fulfill(body='',content_type='application/javascript'))
        await pg.add_init_script(PRE)
        pg.on('pageerror',lambda e: print('ERR',e))
        await pg.goto('http://localhost:8765/bancodequestoes/');await pg.wait_for_timeout(5000)
        await pg.evaluate("()=>{const s=document.getElementById('fDisc');s.value='Biologia';s.dispatchEvent(new Event('input',{bubbles:true}));}");await pg.wait_for_timeout(3000)
        info=await pg.evaluate("()=>{const c=document.querySelector('#viewQ .card');if(!c)return null;c.scrollIntoView();const b=c.querySelector('.ferr [data-f=\"c\"]').getBoundingClientRect(),e=c.querySelector('.ferr [data-f=\"b\"]').getBoundingClientRect();return {id:c.dataset.i,c:[b.x+b.width/2,b.y+b.height/2],b:[e.x+e.width/2,e.y+e.height/2]}}")
        print(info)
        if not info:
            await pg.screenshot(path="/tmp/pen0.png");print(await pg.evaluate("()=>document.body.innerText.slice(0,500)"));return
        cdp=await ctx.new_cdp_session(pg)
        mode=sys.argv[1] if len(sys.argv)>1 else 'pen'
        async def tap(x,y):
            if mode=='touch':
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else:
                await cdp.send('Input.dispatchMouseEvent',{'type':'mousePressed','x':x,'y':y,'button':'left','clickCount':1,'pointerType':'pen'});await cdp.send('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x+1,'y':y+1,'button':'left','clickCount':1,'pointerType':'pen'})
        async def stroke(x,y):
            if mode=='touch':
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
                for k in range(1,20): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+k*8,'y':y+k*2}]})
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else:
                await cdp.send('Input.dispatchMouseEvent',{'type':'mousePressed','x':x,'y':y,'button':'left','clickCount':1,'pointerType':'pen'})
                for k in range(1,20): await cdp.send('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x+k*8,'y':y+k*2,'button':'left','buttons':1,'pointerType':'pen'})
                await cdp.send('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x+160,'y':y+40,'button':'left','clickCount':1,'pointerType':'pen'})
        async def T(t,pts): await cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':pts})
        await tap(*info['c']);await pg.wait_for_timeout(200)
        cv=await pg.evaluate("()=>{const r=document.querySelector('#viewQ .card canvas.anot').getBoundingClientRect();return [r.x,r.y,r.width,r.height]}")
        x,y=cv[0]+100,cv[1]+80
        # pinça: 1 dedo, depois 2 dedos se afastando
        await T('touchStart',[{'x':x,'y':y,'id':1}])
        await T('touchMove',[{'x':x+5,'y':y+5,'id':1}])
        await T('touchStart',[{'x':x+5,'y':y+5,'id':1},{'x':x+60,'y':y+40,'id':2}])
        for k in range(1,10): await T('touchMove',[{'x':x+5-k*6,'y':y+5-k*3,'id':1},{'x':x+60+k*6,'y':y+40+k*3,'id':2}])
        await T('touchEnd',[])
        await pg.wait_for_timeout(200)
        print('apos pinca',await pg.evaluate("(id)=>ANOT[id]?ANOT[id].tracos.length:0",info['id']))
        # um dedo depois funciona
        await stroke(x,y);await pg.wait_for_timeout(200)
        print('apos 1 dedo',await pg.evaluate("(id)=>ANOT[id]?ANOT[id].tracos.length:0",info['id']))
        # marca-texto com poucos pontos (reta longa), borracha no meio do segmento
        await pg.evaluate("(id)=>{ANOT[id].tracos.push({t:'m',c:'#ff0',v:visao(document.querySelector('#viewQ .card')),p:[[0.1,0.6],[0.9,0.6]]});desenhaAnot(document.querySelector('#viewQ .card'))}",info['id'])
        await tap(*info['b']);await pg.wait_for_timeout(200)
        n0=await pg.evaluate("(id)=>ANOT[id].tracos.length",info['id'])
        await tap(cv[0]+cv[2]*0.5,cv[1]+cv[3]*0.6+6);await pg.wait_for_timeout(200)
        print('borracha',n0,'->',await pg.evaluate("(id)=>ANOT[id].tracos.length",info['id']))
        await pg.screenshot(path='/tmp/pen.png')
        await b.close()
asyncio.run(main())
