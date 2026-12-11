/* Rótulo das barras dos gráficos (texto dentro da parte colorida: .bt > .bf). Quando o texto não cabe na parte colorida
   (barra curta: "Tranquila", "Fácil", horas do domingo...), ele sai para fora, logo à direita da parte colorida, na cor do
   texto da página, em vez de aparecer cortado (pedido do Prof. Jazz, 09/12/2026). Vale para Assessoria, Assessoria e Banco. */
(function(){
  var st=document.createElement('style');
  st.textContent='.bt{position:relative}.bt>.bfora{position:absolute;top:0;bottom:0;display:flex;align-items:center;font:700 12px var(--display,inherit);color:var(--ink);white-space:nowrap;pointer-events:none}';
  document.head.appendChild(st);
  function ajusta(){
    document.querySelectorAll('.bt>.bf').forEach(function(f){
      var bt=f.parentElement,fo=bt.querySelector(':scope>.bfora');
      if(f.dataset.txt==null)f.dataset.txt=f.textContent.trim();
      var txt=f.dataset.txt;if(!txt)return;
      if(fo)fo.remove();f.textContent=txt;
      if(!f.offsetWidth)return;                                   /* escondida: mede depois */
      /* mede o próprio texto (com o texto alinhado à direita, o que vaza vai para a esquerda e o scrollWidth não acusa) */
      var r=document.createRange();r.selectNodeContents(f);var tw=r.getBoundingClientRect().width,cs=getComputedStyle(f);
      if(tw+(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0)+6>f.clientWidth){f.textContent='';var s=document.createElement('span');s.className='bfora';s.textContent=txt;
        s.style.left=(f.offsetWidth+8)+'px';bt.appendChild(s);}
    });
  }
  var t;function agenda(){clearTimeout(t);t=setTimeout(ajusta,80);}
  new MutationObserver(function(ms){
    for(var i=0;i<ms.length;i++){var a=ms[i].addedNodes;for(var j=0;j<a.length;j++){var n=a[j];
      if(n.nodeType===1&&!(n.classList&&n.classList.contains('bfora'))&&(n.matches('.bt,.bf')||n.querySelector('.bt>.bf'))){agenda();return;}}}
  }).observe(document.documentElement,{childList:true,subtree:true});
  addEventListener('resize',agenda);addEventListener('load',agenda);
})();
