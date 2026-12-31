# usa a preparação de teste_arrastar_aulas.py
import re
src=open('/home/claude/preparaufu/_dev/ferramentas/teste_arrastar_aulas.py').read().split("CUR=")[0]
exec(src)
import datetime
now=datetime.datetime.utcnow();iso=lambda h:(now-datetime.timedelta(hours=h)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
YTS="""window.YT={Player:function(el,o){const f=document.createElement('iframe');f.id=el.id;f.srcdoc='<body style="margin:0;background:#000;height:100vh;display:grid;place-items:center"><div style="width:100vw;height:56.25vw;background:linear-gradient(135deg,#c33,#36c);border:6px solid #fff;box-sizing:border-box"></div>';el.replaceWith(f);let s=2;const P={getDuration:()=>600,getCurrentTime:()=>60,getVideoLoadedFraction:()=>.3,getPlayerState:()=>s,playVideo(){s=1;o.events.onStateChange({data:1})},pauseVideo(){s=2;o.events.onStateChange({data:2})},isMuted:()=>false,unMute(){},mute(){},setVolume(){},seekTo(){},getPlaybackRate:()=>1,getPlaybackQuality:()=>'hd720',getAvailableQualityLevels:()=>['hd1080','hd720'],setPlaybackQuality(){},getAvailablePlaybackRates:()=>[1,2],destroy(){}};setTimeout(()=>o.events.onReady(),50);return P}};"""
M={'nativo':'',
'sem_api':"delete Element.prototype.requestFullscreen;delete Element.prototype.webkitRequestFullscreen;Element.prototype.requestFullscreen=undefined;Element.prototype.webkitRequestFullscreen=undefined;",
'recusa':"Element.prototype.requestFullscreen=()=>Promise.reject(new Error('x'));",
'mudo':"Element.prototype.requestFullscreen=()=>new Promise(()=>{});",
'webkit':"(()=>{const n=Element.prototype.requestFullscreen,x=document.exitFullscreen;Element.prototype.requestFullscreen=undefined;Element.prototype.webkitRequestFullscreen=function(){n.call(this)};const g=Object.getOwnPropertyDescriptor(Document.prototype,'fullscreenElement').get;Object.defineProperty(document,'webkitFullscreenElement',{get(){return g.call(document)}});Object.defineProperty(document,'fullscreenElement',{get(){}});document.exitFullscreen=undefined;document.webkitExitFullscreen=()=>x.call(document);document.addEventListener('fullscreenchange',e=>{e.stopImmediatePropagation();document.dispatchEvent(new Event('webkitfullscreenchange'))},true)})();"}
def base(aulas,cursos,rpc,extra='',db={}):
    return "Object.assign(window.__DB,%s);"%json.dumps(dict(dict(va_cursos=cursos,va_aulas=aulas,va_feito=[],arquivos=[],pastas=[],va_pdfs=[]),**db))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def ab(url,email,js='',db='',rpc={},w=1180,h=820,ss={},touch=True):
        c=b.new_context(viewport=dict(width=w,height=h),has_touch=touch);pg=c.new_page();pg.er=[];pg.on('pageerror',lambda e:pg.er.append(str(e)[:200]))
        c.route('**/versao.txt*',lambda r:r.fulfill(body='0'));c.route(re.compile('supabase-2'),lambda r:r.fulfill(body=mock+db,content_type='application/javascript'))
        c.route(re.compile('iframe_api'),lambda r:r.fulfill(body='setTimeout(()=>window.onYouTubeIframeAPIReady&&onYouTubeIframeAPIReady(),50);',content_type='application/javascript'));c.route(re.compile('ytimg|googleapis|gstatic'),lambda r:r.abort())
        pg.add_init_script("window.__EMAIL=%s;window.__RPC=%s;%s;%s"%(json.dumps(email),json.dumps(dict(dict(minhas_areas={'turma':True},va_alertas={'n':0},va_medias=[],va_forum=[],is_staff=False,nao_lidas=0,meus_atendimentos=[]),**rpc)),js,''.join("if(!sessionStorage.__i)sessionStorage.setItem('%s','%s');"%k for k in ss.items())+"sessionStorage.__i=1"))
        pg.goto('http://127.0.0.1:8766'+url);return pg
    d0=base(A,C,{})
    for nome,js in M.items():
        for w,h in[(1180,820),(820,1180),(390,800)]:
            pg=ab('/minhasaulas/#a/a5','aluno@x.com',js,d0+YTS,w=w,h=h);pg.wait_for_timeout(1200);pg.click('.cov .big');pg.wait_for_timeout(300)
            pg.click('[data-a=cfg]');pg.click('[data-m=qual]');pg.click('[data-q=hd1080]')
            I="(()=>{const r=document.querySelector('.ply').getBoundingClientRect(),f=document.querySelector('.vw iframe').getBoundingClientRect();return JSON.stringify({ply:[r.x,r.y,r.width,r.height].map(Math.round),video:[f.x,f.y+f.height/3,f.width,f.height/3].map(Math.round),win:[innerWidth,innerHeight],cls:document.querySelector('.ply').className,trava:document.body.className.includes('plycheia')})})()"
            pg.wait_for_timeout(150);antes=json.loads(pg.evaluate(I))['ply'];pg.click('[data-a=fs]');pg.wait_for_timeout(1200);v=json.loads(pg.evaluate(I))
            if w!=820:pg.screenshot(path=f'/tmp/f_{nome}_{w}.png')
            pg.wait_for_timeout(100);pg.evaluate("document.querySelector('[data-a=fs]').click()");pg.wait_for_timeout(1100);z=json.loads(pg.evaluate(I));print(nome,w,'enche' if v['ply'][2:]==v['win'] else 'NAO',v,'| volta',z['ply']==antes,z['cls'],z['trava'],pg.er);pg.context.close()
    # avisos
    AA=[dict(a,publicado_em=iso(500)) for a in A]+[dict(id='s1',curso='c3',modulo='Comentários',titulo='Comentário geral do Simulado 01',video='x',ordem=6,criado='2026',publicado_em=iso(3))]
    mat=dict(arquivos=[dict(id='m1',nome='Lista.pdf',pasta='p1',liberado_em=iso(2))],pastas=[dict(id='p1',nome='Física')])
    t=lambda pg:(pg.inner_text('#matNovo').replace('\n',' ') if pg.query_selector('#matNovo') else None)
    def av(n,aul,db,email='aluno@x.com',url='/minhasaulas/',**k):
        pg=ab(url,email,'',base(aul,C,{},db=db),**k);pg.wait_for_timeout(4200);print(n,'=>',t(pg),pg.er);return pg
    pg=av('1 aula + material',AA,mat);pg.screenshot(path='/tmp/v1.png');pg.click('#matNovo [data-x]');pg.wait_for_timeout(1500);print('  fechou =>',t(pg));pg.click('#matNovo [data-x]');pg.reload();pg.wait_for_timeout(4200);print('  recarregou =>',t(pg))
    pg=av('ver agora',AA,{});pg.click('#matNovo [data-a]');pg.wait_for_timeout(4500);print('  foi para',pg.evaluate('location.href'),pg.evaluate('document.title'),t(pg))
    av('de outra página',AA,{},url='/aulas/')
    av('3 aulas',AA+[dict(AA[-1],id='s2',titulo='Aula 07',publicado_em=iso(1)),dict(AA[-1],id='s3',titulo='Aula 08',publicado_em=iso(2),curso='c2')],{})
    av('arquivo em aula',AA[:-1],dict(va_pdfs=[dict(id='f1',nome='Resolução',aula='a5',criado=iso(1))]))
    av('já concluiu',AA,dict(va_feito=[dict(email='aluno@x.com',aula='s1')]))
    av('sem novidade',AA[:-1],{});av('professor',AA,{},email='jesrrael.santos@gmail.com',rpc={'is_staff':True})
    pg=av('ver como aluno',AA,{},email='jesrrael.santos@gmail.com',rpc={'is_staff':True},ss={'bqufu-va-aluno':'1'})
    pg=av('celular',AA,{},w=390,h=800);pg.screenshot(path='/tmp/v2.png')
    b.close()
