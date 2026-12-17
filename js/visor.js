/* Visualizar (dentro da página, sem marca) e baixar materiais com marca d'água (exceto o admin) (uma vez no meio + rodapé): nome e e-mail de quem está logado.
   PDF: pdf.js (ver) e pdf-lib (baixar), em /js/vendor. Imagem: canvas. Outros tipos: download sem marca (não há como marcar).
   Uso: visorQuem(SB) uma vez; visorBotoes(f) gera o olhinho e a seta; visorMostra(box, obterBlob, {nome,tipo}); visorBaixa(blob,{nome,tipo}). */
(function(){
  var BASE=((document.currentScript&&document.currentScript.src)||'/js/visor.js').replace(/visor\.js.*$/,'');
  var JS={};
  function carrega(src){if(JS[src])return JS[src];JS[src]=new Promise(function(ok,err){var s=document.createElement('script');s.src=src;s.onload=ok;s.onerror=function(){delete JS[src];err(new Error('Não foi possível carregar o visualizador.'));};document.head.appendChild(s);});return JS[src];}
  async function libPdf(){await carrega(BASE+'vendor/pdf.min.js');window.pdfjsLib.GlobalWorkerOptions.workerSrc=BASE+'vendor/pdf.worker.min.js';return window.pdfjsLib;}
  async function libPdfLib(){await carrega(BASE+'vendor/pdf-lib.min.js');return window.PDFLib;}
  var QUEM=null;
  window.visorQuem=async function(SB){if(QUEM)return QUEM;var nome='',email='';
    try{var r=await SB.rpc('meu_nome');nome=(r&&r.data)||'';}catch(e){}
    try{var u=await SB.auth.getUser();email=(u&&u.data&&u.data.user&&u.data.user.email)||'';}catch(e){}
    if(!email&&window.__EMAIL)email=window.__EMAIL;
    /* o Prof. Jazz (admin) baixa sem marca d'água, inclusive no "Ver como aluno"; alunos e assessoras baixam com marca */
    var adm=false;try{var pp=await SB.rpc('meu_papel');adm=!!(pp&&pp.data==='admin');}catch(e){}
    QUEM=adm?{nome:'',email:'',adm:true}:{nome:String(nome).trim(),email:email};return QUEM;};
  function txt(){var q=QUEM||{nome:'',email:''};return (q.nome?q.nome+' · ':'')+(q.email||'');}
  window.visorEhPdf=function(i){return /pdf/i.test(i.tipo||'')||/\.pdf$/i.test(i.nome||'');};
  window.visorEhImg=function(i){return /^image\//i.test(i.tipo||'')||/\.(png|jpe?g|gif|webp|bmp)$/i.test(i.nome||'');};
  window.visorPodeVer=function(i){return visorEhPdf(i)||visorEhImg(i);};
  var OLHO='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1.5 12S5.5 4.5 12 4.5 22.5 12 22.5 12 18.5 19.5 12 19.5 1.5 12 1.5 12z"/><circle cx="12" cy="12" r="3.2"/></svg>';
  var SETA='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5v12M6.5 10.5 12 16l5.5-5.5M4 20.5h16"/></svg>';
  window.visorBotoes=function(id,info){return (visorPodeVer(info)?'<button class="btn vbt" data-ver="'+id+'" title="Visualizar aqui" aria-label="Visualizar">'+OLHO+'</button>':'')+
    '<button class="btn vbt" data-baixa="'+id+'" title="Baixar" aria-label="Baixar">'+SETA+'</button>';};
  /* marca d'água no canvas: texto diagonal repetido + rodapé */
  function marca(ctx,w,h){var t=txt();if(!t)return;ctx.save();var fs=Math.max(14,Math.round(w/24));
    ctx.font='700 '+fs+'px Arial, sans-serif';while(ctx.measureText(t).width>w*0.95&&fs>10){fs--;ctx.font='700 '+fs+'px Arial, sans-serif';}
    ctx.fillStyle='rgba(40,52,74,0.14)';ctx.textAlign='center';ctx.textBaseline='middle';ctx.translate(w/2,h/2);ctx.rotate(-Math.PI/6);ctx.fillText(t,0,0);
    ctx.restore();ctx.save();var fr=Math.max(10,Math.round(w/70));ctx.font='600 '+fr+'px Arial, sans-serif';ctx.fillStyle='rgba(40,52,74,0.55)';ctx.textAlign='center';
    ctx.fillText('Material exclusivo de '+t+' · PREPARA UFU',w/2,h-fr*0.9);ctx.restore();}
  /* PDF: só as páginas perto da tela ficam desenhadas (IntersectionObserver); as que saem de perto são apagadas.
     Antes desenhava TODAS as páginas em resolução dobrada: numa apostila grande passava de 1 GB e o Safari do iPad
     derrubava a página ("Um problema ocorreu repetidamente", 08/12/2026). Cada página também tem teto de pixels. */
  var DOCV=null;
  function fechaDoc(){if(DOCV){try{DOCV.obs.disconnect();}catch(e){}try{DOCV.doc.destroy();}catch(e){}DOCV=null;}}
  function solta(d){var c=d.querySelector('canvas');if(c){c.width=0;c.height=0;c.remove();}d._ok=false;}
  window.visorMostra=async function(box,obterBlob,info){fechaDoc();box.hidden=false;box.innerHTML='<p class="vmsg">Abrindo…</p>';
    try{var blob=await obterBlob();
      if(visorEhPdf(info)){var lib=await libPdf();var doc=await lib.getDocument({data:new Uint8Array(await blob.arrayBuffer())}).promise;blob=null;
        box.innerHTML='<div class="vtopo"><b>'+esc(info.nome)+'</b><span>'+doc.numPages+' página'+(doc.numPages>1?'s':'')+'</span><button class="btn vfecha" type="button">Fechar</button></div><div class="vpags"></div>';
        box.querySelector('.vfecha').onclick=function(){fechaDoc();box.hidden=true;box.innerHTML='';};
        var pags=box.querySelector('.vpags'),larg=Math.min(pags.clientWidth||box.clientWidth||800,1100),dpr=Math.min(2,window.devicePixelRatio||1),MAXPX=4e6;
        var p1=await doc.getPage(1),r1=p1.getViewport({scale:1});
        var desenha=async function(d){if(d._ok||d._indo)return;d._indo=true;
          try{var pg=await doc.getPage(+d.dataset.p),v0=pg.getViewport({scale:1});d.style.aspectRatio=v0.width+'/'+v0.height;
            var s=(d.clientWidth||larg)/v0.width*dpr,px=v0.width*v0.height*s*s;if(px>MAXPX)s*=Math.sqrt(MAXPX/px);
            var vp=pg.getViewport({scale:s}),c=document.createElement('canvas');c.width=Math.floor(vp.width);c.height=Math.floor(vp.height);c.oncontextmenu=function(e){e.preventDefault();};
            await pg.render({canvasContext:c.getContext('2d'),viewport:vp}).promise;try{pg.cleanup();}catch(e){}
            if(!d._vis||!d.isConnected){c.width=0;c.height=0;}else{solta(d);d.appendChild(c);d._ok=true;}
          }catch(e){}finally{d._indo=false;}
          if(d._vis&&!d._ok&&d.isConnected&&DOCV&&DOCV.doc===doc)desenha(d);};
        var obs=new IntersectionObserver(function(es){es.forEach(function(e){var d=e.target;d._vis=e.isIntersecting;if(e.isIntersecting)desenha(d);else solta(d);});},{root:pags,rootMargin:'1400px 0px'});
        DOCV={doc:doc,obs:obs};
        for(var i=1;i<=doc.numPages;i++){var d=document.createElement('div');d.className='vpg';d.dataset.p=i;d.style.aspectRatio=r1.width+'/'+r1.height;pags.appendChild(d);obs.observe(d);}
      }else if(visorEhImg(info)){var bmp=await createImageBitmap(blob);var c2=document.createElement('canvas');c2.width=bmp.width;c2.height=bmp.height;var x2=c2.getContext('2d');x2.drawImage(bmp,0,0);
        c2.style.maxWidth='100%';c2.oncontextmenu=function(e){e.preventDefault();};
        box.innerHTML='<div class="vtopo"><b>'+esc(info.nome)+'</b><button class="btn vfecha" type="button">Fechar</button></div><div class="vpags"></div>';box.querySelector('.vpags').appendChild(c2);
        box.querySelector('.vfecha').onclick=function(){box.hidden=true;box.innerHTML='';};
      }else box.innerHTML='<p class="vmsg">Este tipo de arquivo não abre aqui. Use o botão de download.</p>';
    }catch(e){box.innerHTML='<p class="vmsg">Não foi possível abrir: '+esc(e.message||e)+'</p>';}};
  /* miniatura da 1ª página de um PDF (url ou Blob) → dataURL JPEG; com url o pdf.js pede só os pedaços necessários quando o servidor aceita */
  window.visorMiniatura=async function(src,larg){var lib=await libPdf();larg=larg||360;
    var arg=(typeof src==='string')?{url:src,disableAutoFetch:true,disableStream:true}:{data:new Uint8Array(await src.arrayBuffer())};
    var doc=await lib.getDocument(arg).promise;try{var pg=await doc.getPage(1),v0=pg.getViewport({scale:1}),vp=pg.getViewport({scale:larg/v0.width});
      var c=document.createElement('canvas');c.width=Math.floor(vp.width);c.height=Math.floor(vp.height);await pg.render({canvasContext:c.getContext('2d'),viewport:vp}).promise;
      var u=c.toDataURL('image/jpeg',0.85);c.width=0;c.height=0;return {url:u,pags:doc.numPages};}finally{try{doc.destroy();}catch(e){}}};
  function semAcento(s){return String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^\x20-\x7E]/g,'');}
  window.visorBaixa=async function(blob,info){var out=blob,nome=info.nome||'arquivo';
    try{if(visorEhPdf(info)&&txt()){var L=await libPdfLib();var pdf=await L.PDFDocument.load(await blob.arrayBuffer(),{ignoreEncryption:true});
        var font=await pdf.embedFont(L.StandardFonts.HelveticaBold),t=txt();try{font.encodeText(t+' Material exclusivo de');}catch(e){t=semAcento(t);}
        var pe='Material exclusivo de '+t+' · PREPARA UFU';try{font.encodeText(pe);}catch(e){pe=semAcento(pe);}
        pdf.getPages().forEach(function(p){var s=p.getSize(),w=s.width,h=s.height,fs=Math.max(10,w/24);while(font.widthOfTextAtSize(t,fs)>w*0.95&&fs>8)fs-=0.5;
          var tw=font.widthOfTextAtSize(t,fs),a=Math.PI/6,cx=w/2-(tw/2)*Math.cos(a)+(fs*0.35)*Math.sin(a),cy=h/2-(tw/2)*Math.sin(a)-(fs*0.35)*Math.cos(a);
          p.drawText(t,{x:cx,y:cy,size:fs,font:font,color:L.rgb(0.16,0.2,0.29),opacity:0.14,rotate:L.degrees(30)});
          var fr=Math.max(7,w/80),pw=font.widthOfTextAtSize(pe,fr);p.drawText(pe,{x:(w-pw)/2,y:fr*0.9,size:fr,font:font,color:L.rgb(0.16,0.2,0.29),opacity:0.6});});
        out=new Blob([await pdf.save()],{type:'application/pdf'});}
      else if(visorEhImg(info)&&txt()){var bmp=await createImageBitmap(blob);var c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;var x=c.getContext('2d');x.drawImage(bmp,0,0);marca(x,c.width,c.height);
        var jpg=/jpe?g/i.test(info.tipo||nome);out=await new Promise(function(ok){c.toBlob(ok,jpg?'image/jpeg':'image/png',0.92);});if(!jpg)nome=nome.replace(/\.[a-z0-9]+$/i,'')+'.png';}
    }catch(e){alert('Não foi possível colocar a marca d\'água neste arquivo ('+(e.message||e)+'). Ele não foi baixado.');return;}
    var a=document.createElement('a');a.href=URL.createObjectURL(out);a.download=nome;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},4000);};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  var css=document.createElement('style');css.textContent=
    '.vbt{display:inline-grid;place-items:center;width:40px;height:40px;padding:0}'+
    '.visor{border:1px solid var(--line,#3a4256);border-radius:14px;background:var(--card,#101a2b);padding:10px;margin:-2px 0 4px}.visor[hidden]{display:none}'+
    '.visor .vtopo{display:flex;align-items:center;gap:10px;margin:0 2px 10px}.visor .vtopo b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.visor .vtopo span{color:var(--muted,#8a94a6);font-size:13px}'+
    '.visor .vpg{width:100%;max-width:1100px;flex:none;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.35)}.visor .vpg canvas{display:block;width:100%;height:100%;box-shadow:none}'+
    '.visor .vpags{display:flex;flex-direction:column;gap:10px;align-items:center;max-height:80vh;overflow:auto;border-radius:10px;background:#525659;padding:10px}.visor canvas{background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.35);border-radius:2px;user-select:none}'+
    '.visor .vmsg{margin:6px 4px;color:var(--muted,#8a94a6)}';
  document.head.appendChild(css);
})();
