/* Miniaturas dos documentos em Materiais (Aulas e materiais + pastas da assessoria).
   - Dois modos: "grade" (miniaturas, padrão) e "lista" (como antes). Escolha guardada em localStorage 'bqufu-mat-modo'.
   - A miniatura é a 1ª página do PDF (ou a própria imagem), gerada no navegador do professor quando ele abre a pasta
     e o arquivo ainda não tem; vai para o bucket público "capas" em thumbs/<path>.webp e o caminho fica na coluna "capa".
   - Usa a mesma linha do arquivo (.arq / .marq): só troca a classe do contêiner, então botões e eventos continuam iguais. */
(function(){
  var K='bqufu-mat-modo';
  function modo(){try{return localStorage.getItem(K)==='lista'?'lista':'grade';}catch(e){return 'grade';}}
  function setModo(m){try{localStorage.setItem(K,m);}catch(e){}}
  function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function ico(n){return typeof ICO3==='function'?ICO3(n):'';}
  function tipoIco(f){var t=(f.tipo||'')+' '+(f.nome||'').toLowerCase();
    return /pdf/.test(t)?'pdf':/image|\.(png|jpe?g|webp|gif)\b/.test(t)?'imagem':/sheet|excel|csv|\.xlsx?\b/.test(t)?'planilha':/word|document|\.docx?\b/.test(t)?'word':/video|\.mp4\b/.test(t)?'video':/audio|\.mp3\b/.test(t)?'audio':/presentation|powerpoint|\.pptx?\b/.test(t)?'apresentacao':'outro';}
  function pode(f){var k=tipoIco(f);return k==='pdf'||k==='imagem';}
  function url(SB,capa){try{return SB.storage.from('capas').getPublicUrl(capa).data.publicUrl;}catch(e){return '';}}

  var css=document.createElement('style');css.textContent=
    '.vmodo{display:inline-flex;gap:2px;padding:3px;border:1px solid var(--line);border-radius:999px;background:var(--bg);margin:14px 0 0}'+
    '.vmodo button{border:0;background:none;color:var(--muted);font:600 13px var(--body,system-ui);padding:5px 12px;border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}'+
    '.vmodo button.on{background:var(--azul,#3A8CCB);color:#fff}.vmodo svg{width:15px;height:15px}'+
    '.th{display:none}'+
    '.vgrade{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px}'+
    '.vgrade>.arq,.vgrade>.marq{flex-direction:column;align-items:stretch;gap:8px;padding:10px;min-width:0}'+
    '.vgrade .th{display:grid;place-items:center;aspect-ratio:3/4;border-radius:9px;overflow:hidden;background:var(--soft,rgba(127,127,127,.12));border:1px solid var(--line);cursor:pointer;position:relative;transition:transform .15s,box-shadow .15s}'+
    '.vgrade .th:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(0,0,0,.18)}'+
    '.vgrade .th img.cap{width:100%;height:100%;object-fit:cover;object-position:top;background:#fff}'+
    '.vgrade .th .ico3d{width:66px;height:66px}.vgrade .th.gerando::after{content:"gerando miniatura…";position:absolute;bottom:6px;left:0;right:0;text-align:center;font:600 11px var(--body,system-ui);color:var(--muted)}'+
    '.vgrade .fi,.vgrade .mai{display:none!important}'+
    '.vgrade .tx,.vgrade>.marq>div:not(.bt):not(.th){min-width:0}'+
    '.vgrade .tx b,.vgrade>.marq>div>b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:14px;line-height:1.3}'+
    '.vgrade .tx span,.vgrade>.marq small{font-size:12px}'+
    '.vgrade .lib{display:flex;flex-direction:column;align-items:flex-start;gap:2px;margin-top:4px;text-align:left}'+
    '.vgrade .bt{display:flex;gap:6px;flex-wrap:wrap;margin-top:auto;margin-left:0;justify-content:flex-start}'+
    '.vgrade .visor{grid-column:1/-1}';
  document.head.appendChild(css);

  var GRADE='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>';
  var LISTA='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M8 6h13M8 12h13M8 18h13"/><circle cx="3.5" cy="6" r="1"/><circle cx="3.5" cy="12" r="1"/><circle cx="3.5" cy="18" r="1"/></svg>';

  window.Mini={
    modo:modo,
    /* se a miniatura falhar (rede lenta, cache), tenta de novo até 3 vezes com um pequeno atraso */
    denovo:function(im){var n=+(im.dataset.t||0);if(n>=3)return;im.dataset.t=n+1;setTimeout(function(){var b=im.src.split('?')[0];im.src=b+'?r='+Date.now();},800*(n+1));},
    classe:function(){return modo()==='grade'?' vgrade':'';},
    barra:function(){var m=modo();return '<div class="vmodo" role="group" aria-label="Modo de visualização"><button type="button" data-vm="grade" class="'+(m==='grade'?'on':'')+'" aria-pressed="'+(m==='grade')+'">'+GRADE+'Miniaturas</button><button type="button" data-vm="lista" class="'+(m==='lista'?'on':'')+'" aria-pressed="'+(m==='lista')+'">'+LISTA+'Lista</button></div>';},
    th:function(SB,f){var u=f.capa?url(SB,f.capa):'';
      return '<div class="th" data-th="'+esc(f.id)+'" title="Abrir '+esc(f.nome)+'">'+(u?'<img class="cap" loading="lazy" alt="" src="'+esc(u)+'" onerror="Mini.denovo(this)">':ico(tipoIco(f)))+'</div>';},
    /* liga a troca de modo, o clique na miniatura e (professor) a geração das miniaturas que faltam */
    liga:function(root,SB,L,opt){
      root.querySelectorAll('[data-vm]').forEach(function(b){b.onclick=function(){setModo(b.dataset.vm);root.querySelectorAll('[data-vm]').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b);});
        root.querySelectorAll('.arqs,.marqs').forEach(function(c){c.classList.toggle('vgrade',b.dataset.vm==='grade');});if(b.dataset.vm==='grade'&&opt.admin)gera(root,SB,L,opt);};});
      root.querySelectorAll('[data-th]').forEach(function(t){t.onclick=function(){var card=t.parentElement;var b=card.querySelector('[data-ver]')||card.querySelector('[data-baixa]');if(b)b.click();};});
      if(opt.admin&&modo()==='grade')gera(root,SB,L,opt);
    }
  };

  /* ---------- geração (só professor) ---------- */
  var fila=Promise.resolve(),feitos={};
  function carrega(src){return new Promise(function(ok,er){if(document.querySelector('script[data-mini="'+src+'"]')){var t=setInterval(function(){if(window.pdfjsLib){clearInterval(t);ok();}},50);return;}var s=document.createElement('script');s.src=src;s.dataset.mini=src;s.onload=ok;s.onerror=er;document.head.appendChild(s);});}
  function pdfLib(){if(window.pdfjsLib)return Promise.resolve(window.pdfjsLib);return carrega('/js/vendor/pdf.min.js').then(function(){window.pdfjsLib.GlobalWorkerOptions.workerSrc='/js/vendor/pdf.worker.min.js';return window.pdfjsLib;});}
  function canvasBlob(c){return new Promise(function(ok){c.toBlob(function(b){ok(b);},'image/webp',0.82);});}
  function desenha(fonte,w,h){var L=360,esc2=L/w,c=document.createElement('canvas');c.width=L;c.height=Math.round(h*esc2);var x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);return {c:c,x:x,esc:esc2};}
  function miniatura(SB,f,bucket){
    return SB.storage.from(bucket).createSignedUrl(f.path,900).then(function(r){if(r.error||!r.data)throw new Error('sem acesso');var u=r.data.signedUrl;
      if(tipoIco(f)==='imagem')return new Promise(function(ok,er){var im=new Image();im.crossOrigin='anonymous';im.onload=function(){var d=desenha(im,im.naturalWidth,im.naturalHeight);d.x.drawImage(im,0,0,d.c.width,d.c.height);canvasBlob(d.c).then(ok);};im.onerror=er;im.src=u;});
      return pdfLib().then(function(lib){return lib.getDocument({url:u,disableAutoFetch:true,disableStream:false,rangeChunkSize:131072}).promise;}).then(function(doc){return doc.getPage(1).then(function(pg){
        var v=pg.getViewport({scale:1}),d=desenha(null,v.width,v.height),vv=pg.getViewport({scale:d.esc});return pg.render({canvasContext:d.x,viewport:vv}).promise.then(function(){doc.destroy();return canvasBlob(d.c);});});});
    });
  }
  function gera(root,SB,L,opt){
    L.filter(function(f){return !f.capa&&pode(f)&&f.path&&!feitos[f.id];}).forEach(function(f){feitos[f.id]=1;
      var el=root.querySelector('[data-th="'+f.id+'"]');if(el)el.classList.add('gerando');
      fila=fila.then(function(){var bucket=opt.bucket(f),capa='thumbs/'+f.path+'.webp';
        return miniatura(SB,f,bucket).then(function(blob){if(!blob)throw new Error('sem imagem');return SB.storage.from('capas').upload(capa,blob,{upsert:true,contentType:'image/webp'});})
        .then(function(r){if(r&&r.error)throw r.error;f.capa=capa;return opt.salva(f,capa);})
        .then(function(){var t=root.querySelector('[data-th="'+f.id+'"]');if(t){t.classList.remove('gerando');t.innerHTML='<img class="cap" alt="" src="'+esc(url(SB,capa))+'">';}})
        .catch(function(e){var t=root.querySelector('[data-th="'+f.id+'"]');if(t)t.classList.remove('gerando');try{console.warn('miniatura',f.nome,e&&e.message||e);}catch(x){}});});
    });
  }
})();
