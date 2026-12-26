import base64,sys
from playwright.sync_api import sync_playwright
import subprocess,time
srv=subprocess.Popen(['python3','-m','http.server','8765','-d','/home/claude/preparaufu'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':900});pg.on('pageerror',lambda e:print('ERR',e))
    mock=open('/home/claude/preparaufu/_dev/ferramentas/mock_supabase.js').read()
    pg.route('**/supabase-2.45.4.min.js',lambda r:r.fulfill(body=mock,content_type='text/javascript'));pg.route('**/lt/**',lambda r:r.fulfill(path='/tmp/lt/'+r.request.url.split('/lt/')[1]))
    pg.goto('http://localhost:8765/bancodequestoes/');pg.wait_for_timeout(2500)
    pg.evaluate("""async()=>{sbJSON=async p=>(await fetch('/lt/'+p)).json();imgURL=async o=>'/lt/q.jpg';B=await sbJSON('B.json');cart=B.map(o=>o.i);nomeLista=async()=>'Aluno Teste';}""")
    for fn,ext in(('makePdf','pdf'),('makeDocx','docx')):
        t=time.time();s=pg.evaluate("async f=>{const r=await window.eval(f)();const u=new Uint8Array(await r.blob.arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return [btoa(s),r.aviso||''];}",fn);d=base64.b64decode(s[0]);open('/tmp/lt/s.'+ext,'wb').write(d);print(fn,len(d),s[1],round(time.time()-t,1))
    pg.evaluate("()=>{$('pdfGab').checked=false;$('pdfGab').dispatchEvent(new Event('change'))}");print('sem gab',pg.evaluate("()=>[querRes(),$('pdfRes').disabled]"))
    b.close()
finally:srv.kill()
