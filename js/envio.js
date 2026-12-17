/* Envio de arquivos com barra de progresso + cor das mensagens (pedido do Prof. Jazz, 17/12/2026).
   Carregar logo depois do supabase-js e ANTES de supabase.createClient. Troca, em todo cliente criado na página,
   storage.from(bucket).upload(...) por um envio via XMLHttpRequest que mostra um cartão no canto da tela com
   barra, porcentagem e MB enviados. Mesma resposta do supabase-js ({data:{path,id,fullPath},error}).
   Arquivos pequenos (até 150 KB) seguem pelo caminho normal, sem cartão.
   msgCor(el,texto): mensagens de andamento ("Enviando…") em cinza, de sucesso ("Salvo", "enviado") em verde, erros em vermelho. */
(function(){
  if(window.__ENVIO)return;window.__ENVIO=1;
  var MB=function(b){return (b/1048576).toLocaleString('pt-BR',{maximumFractionDigits:1,minimumFractionDigits:1})+' MB';};
  function caixa(){var b=document.getElementById('upBox');if(b)return b;b=document.createElement('div');b.id='upBox';
    var s=document.createElement('style');s.textContent='#upBox{position:fixed;right:18px;bottom:18px;z-index:9999;display:flex;flex-direction:column;gap:8px;width:min(340px,calc(100vw - 36px));font-family:inherit}'+
      '#upBox .upi{background:#16304F;color:#fff;border-radius:14px;padding:11px 14px;box-shadow:0 10px 30px rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.12);transition:opacity .4s}'+
      '#upBox .upn{display:flex;justify-content:space-between;gap:10px;font-size:13.5px;font-weight:700}#upBox .upn span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#upBox .upn b{flex:none;color:#DDDD24}'+
      '#upBox .upb{height:8px;border-radius:5px;background:rgba(255,255,255,.15);margin:8px 0 5px;overflow:hidden}#upBox .upb i{display:block;height:100%;width:0;border-radius:5px;background:linear-gradient(90deg,#3A8CCB,#7fd6ff);transition:width .2s}'+
      '#upBox .ups{font-size:12px;color:#cfe0f3}#upBox .upi.ok .upb i{background:#1BAF7A}#upBox .upi.ok .upn b{color:#5fe0a5}#upBox .upi.er .upb i{background:#e5484d}#upBox .upi.er .upn b{color:#ff8b8b}';
    document.head.appendChild(s);document.body.appendChild(b);return b;}
  function cartao(nome,tot){var i=document.createElement('div');i.className='upi';
    i.innerHTML='<div class="upn"><span></span><b>0%</b></div><div class="upb"><i></i></div><div class="ups">Enviando… 0,0 de '+MB(tot)+'</div>';
    i.querySelector('span').textContent=nome;caixa().appendChild(i);return i;}
  function xhrUp(c,bucket,path,file,opts){return c.auth.getSession().then(function(r){
    var tok=(r&&r.data&&r.data.session&&r.data.session.access_token)||c.supabaseKey;
    return new Promise(function(ok){var tot=file.size,nome=file.name||path.split('/').pop(),it=cartao(nome,tot);
      var x=new XMLHttpRequest(),url=c.supabaseUrl.replace(/\/$/,'')+'/storage/v1/object/'+bucket+'/'+path.split('/').map(encodeURIComponent).join('/');
      x.open('POST',url);x.setRequestHeader('Authorization','Bearer '+tok);x.setRequestHeader('apikey',c.supabaseKey);
      x.setRequestHeader('x-upsert',opts.upsert?'true':'false');x.setRequestHeader('cache-control','max-age='+(opts.cacheControl||3600));
      x.setRequestHeader('Content-Type',opts.contentType||file.type||'application/octet-stream');
      x.upload.onprogress=function(e){if(!e.lengthComputable)return;var p=Math.round(100*e.loaded/e.total);it.querySelector('i').style.width=p+'%';it.querySelector('.upn b').textContent=p+'%';it.querySelector('.ups').textContent='Enviando… '+MB(e.loaded)+' de '+MB(e.total);};
      var fim=function(okk,msg){it.classList.add(okk?'ok':'er');it.querySelector('i').style.width='100%';it.querySelector('.upn b').textContent=okk?'Enviado':'Falhou';
        it.querySelector('.ups').textContent=okk?MB(tot)+' enviados':msg;setTimeout(function(){it.style.opacity='0';setTimeout(function(){it.remove();},450);},okk?2500:6000);};
      x.onload=function(){var j={};try{j=JSON.parse(x.responseText||'{}');}catch(e){}
        if(x.status>=200&&x.status<300){fim(true);ok({data:{path:path,id:j.Id||j.id||null,fullPath:j.Key||(bucket+'/'+path)},error:null});}
        else{var m=j.message||j.error||('erro '+x.status);fim(false,m);ok({data:null,error:{message:m,statusCode:String(j.statusCode||x.status)}});}};
      x.onerror=function(){fim(false,'A conexão caiu durante o envio.');ok({data:null,error:{message:'A conexão caiu durante o envio. Tente de novo.'}});};
      x.send(file);});});}
  /* client.storage é um getter que cria um StorageClient novo a cada acesso: o ajuste vai no protótipo, uma vez,
     usando o último cliente criado na página (as páginas têm um só) para a sessão, a URL e a chave */
  var CLI=null;
  function patch(c){if(!c)return c;CLI=c;try{var st=c.storage,proto=Object.getPrototypeOf(st);
    if(proto&&proto!==Object.prototype&&!proto.__envio){proto.__envio=1;var fr=proto.from;
      proto.from=function(b){var api=fr.call(this,b),orig=api.upload.bind(api),c2=CLI;
        api.upload=function(path,file,opts){if(!c2||!file||!(file.size>150*1024)||typeof XMLHttpRequest==='undefined'||!c2.supabaseUrl)return orig(path,file,opts);
          return xhrUp(c2,b,path,file,opts||{}).catch(function(){return orig(path,file,opts);});};return api;};}}catch(e){}
    return c;}
  if(window.supabase&&window.supabase.createClient){var cc=window.supabase.createClient;window.supabase.createClient=function(){return patch(cc.apply(this,arguments));};}
  window.msgCor=function(el,t){if(!el)return;t=t||'';el.textContent=t;
    el.style.color=!t?'':/^(Enviando|Salvando|Gerando|Lendo|Preparando|Carregando|Processando|Comprimindo|Montando|Atualizando|Excluindo|Apagando)/i.test(t)?'var(--muted)':
      (/^(N[aã]o |Erro|Falh|Marque|D[eê] |Escolha|Informe|Preencha|Confira|O link|A conex)/i.test(t)?'':(/(enviad|salv[oa]|pront|conclu|✓|atualizad)/i.test(t)?'#1BAF7A':''));};
})();
