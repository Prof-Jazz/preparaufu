# Teste da tela: questão em dois filtros (árvore, total, cartão e Gerar lista) com banco fictício.
import json,subprocess,time
from playwright.sync_api import sync_playwright
R='/home/claude/preparaufu'
srv=subprocess.Popen(['python3','-m','http.server','8766','-d',R],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
def q(i,t,s,d='Matemática'):return dict(i=i,a=2027,p='T2027',c='',q=1,d=d,t=t,s=s,n='M',g='A',x='texto',k='',kt='',b='')
BK=[q('T2027_08','Funções','Função composta e inversa'),q('C2027_21','Matrizes e determinantes','Determinantes'),q('ZZ','Funções','Função quadrática')]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':1000});pg.on('pageerror',lambda e:print('ERR',e))
    mock=open(R+'/_dev/ferramentas/mock_supabase.js').read()
    mock=mock.replace("storage:{from:()=>({","storage:{from:()=>({download:async p=>({data:new Blob([p==='banco.json'?%s:'[]']),error:null}),"%json.dumps(json.dumps(BK)))
    pg.route('**/supabase-2.45.4.min.js',lambda r:r.fulfill(body=mock,content_type='text/javascript'))
    pg.goto('http://localhost:8766/bancodequestoes/');pg.wait_for_timeout(3500)
    print('B',pg.evaluate("B.map(o=>[o.i,o.tx||null])"))
    pg.evaluate("()=>{FAB.add('Matemática');['Funções','Sequências','Matrizes e determinantes'].forEach(t=>FAB.add('Matemática'+SEP+t));fTreeDraw();}")
    print('arvore',pg.evaluate("[...document.querySelectorAll('#fTree .gn')].map(e=>e.innerText.replace(/\\s+/g,' ')).join(' | ')"))
    pg.evaluate("document.querySelector('#fTree [data-fs=\"Progressão aritmética\"]').click()");pg.wait_for_timeout(600)
    print('PA',pg.evaluate("[filtered().map(o=>o.i),[...document.querySelectorAll('.card .path')].map(e=>e.innerText)]"))
    pg.evaluate("document.querySelector('#fTree [data-fs=\"Progressão aritmética\"]').click()")
    pg.evaluate("document.querySelector('#fTree [data-ft=\"Funções\"]:not([data-fs])').click()");print('Funções',pg.evaluate("filtered().map(o=>o.i)"))
    pg.evaluate("document.querySelector('#fTree [data-fs=\"Função afim\"]').click()");print('Funções sem afim (a T2027_08 fica pela composta)',pg.evaluate("filtered().map(o=>o.i)"))
    pg.evaluate("()=>{GAB.add('Matemática');gerTela();const i=document.querySelector('#gTops [data-t=\"Sequências\"]');i.click();}");print('ger',pg.evaluate("[[...GSEL].map(k=>k.split(SEP).join('>')),$('gSel').innerText]"))
    b.close()
finally:srv.kill()
