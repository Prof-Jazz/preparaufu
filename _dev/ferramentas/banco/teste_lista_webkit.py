import http.server,threading,os,sys,base64,json
os.environ['WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS']='1'
R='/home/claude/preparaufu'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def translate_path(s,p):
        p=p.split('?')[0]
        if 'supabase-2.45' in p:return R+'/_dev/ferramentas/mock_supabase.js'
        if p.startswith('/lt/'):return '/tmp/lt/'+p[4:]
        p=R+p;return p+'index.html' if p.endswith('/') else p
    def do_POST(s):
        d=s.rfile.read(int(s.headers['Content-Length']));open('/tmp/lt/'+os.path.basename(s.path),'wb').write(d);print(s.path,len(d),flush=True);s.send_response(200);s.end_headers()
        if s.path.startswith('/fim'):print(d.decode());os._exit(0)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
import gi;gi.require_version('Gtk','3.0');gi.require_version('WebKit2','4.1')
from gi.repository import Gtk,WebKit2,GLib
w=Gtk.Window();w.set_default_size(1200,900);v=WebKit2.WebView();w.add(v);w.show_all()
JS="""(async()=>{let m='';try{sbJSON=async p=>(await fetch('/lt/'+p)).json();imgURL=async o=>'/lt/q.jpg';B=await sbJSON('B.json');cart=B.map(o=>o.i);nomeLista=async()=>'x';const t=Date.now();const r=await makePdf();await fetch('/wk.pdf',{method:'POST',body:r.blob});m='ok '+(r.aviso||'')+' '+(Date.now()-t)+'ms '+navigator.userAgent;}catch(e){m='ERRO '+e+' '+e.stack;}await fetch('/fim.txt',{method:'POST',body:m});})()"""
def go():v.run_javascript(JS,None,None);return False
v.connect('load-changed',lambda a,e:GLib.timeout_add(3000,go) if e==WebKit2.LoadEvent.FINISHED else None)
GLib.timeout_add_seconds(70,lambda:(print('tempo'),os._exit(1)))
v.load_uri('http://127.0.0.1:8766/bancodequestoes/');Gtk.main()
