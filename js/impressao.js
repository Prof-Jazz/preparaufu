/* Impressão em modo claro (24/12/2026, pedido do Jazz): o que o aluno imprime sai com fundo branco, sem o menu e o cabeçalho
   da plataforma e sem o cabeçalho/rodapé que o navegador põe na folha (título, endereço, data). Vale para o raio-x (Análise de
   Incidência), os resultados dos simulados (.spdash e a Correção), o Plano de Estudos (só a semana aberta) e o Cronograma Semanal
   (que já montava a própria folha em #printArea). Download NÃO passa por aqui: continua com marca d'água (js/visor.js).
   Botão: <button class="btn" data-impr>…</button>. Ctrl/Cmd+P usa o botão de imprimir da tela, quando existe. */
(function(){
  var css=document.createElement('style');css.id='imprCss';css.textContent=
'@media print{'+
'body.impr{background:#fff!important;color:#141A2E!important;padding:0!important;margin:0!important;min-height:0!important}'+
'body.impr *{-webkit-print-color-adjust:exact;print-color-adjust:exact;box-shadow:none!important;animation:none!important}'+
'body.impr:not(.impr-correcao)>*:not(main):not(:has(main)):not(#printArea){display:none!important}'+
'body.impr:not(.impr-correcao) main{display:block!important;max-width:none!important;width:auto!important;margin:0!important;padding:0!important}'+
'body.impr .btn,body.impr button.sdb,body.impr select,body.impr .sdact,body.impr .live{display:none!important}'+
/* cronograma: blocos claros com a cor da matéria na borda (menos tinta) */
'.cgc{background-color:#fff!important}.cb[style*="--bc"]{background:#fff!important;color:#141A2E!important;border:1px solid var(--bc)!important;border-left-width:6px!important;padding-left:5px!important}.cb[style*="--bc"] b{color:var(--bc)}.cb.prepara{background:#fff!important;color:#16304F!important;border:2px solid #16304F!important}.cb.sim{background:#fff!important;color:#212529!important;border:2px solid #212529!important}.cb.fixo{background:#F6F7FA!important}'+
/* raio-x */
'body.impr-raiox .wrap{display:block!important;padding:0!important;margin:0!important;max-width:none!important}body.impr-raiox .wrap>*:not(main),body.impr-raiox main>*:not(#viewI),body.impr-raiox .rxn{display:none!important}'+
'body.impr-raiox #viewI{zoom:.74}body.impr-raiox .rxh{background:#fff!important;color:#141A2E!important;padding:0 0 12px!important;border-radius:0!important;border-bottom:4px solid #DDDD24!important}body.impr-raiox .rxh span{color:#3A8CCB!important}body.impr-raiox .rxh h2{color:#141A2E!important}body.impr-raiox .rxh h2 em,body.impr-raiox .rxh p{color:#5C6380!important}body.impr-raiox .rxa{display:none!important}'+
'body.impr-raiox .kpis{grid-template-columns:repeat(4,minmax(0,1fr))!important}body.impr-raiox .k-a{background:#fff!important;border:1px solid #DDE1EC!important;color:#141A2E!important}body.impr-raiox .k-a span,body.impr-raiox .k-a small{color:#5C6380!important}body.impr-raiox .kpi{padding:12px 14px!important}'+
'body.impr-raiox .nvg.n3{grid-template-columns:minmax(0,1fr) minmax(0,1.25fr) minmax(0,1fr)!important}body.impr-raiox .nvg.n2{grid-template-columns:repeat(2,minmax(0,1fr))!important}body.impr-raiox .nvg.n3 .nvts,body.impr-raiox .nvts{grid-column:auto!important;grid-template-columns:minmax(0,1fr)!important;grid-template-rows:1fr 1fr!important}body.impr-raiox .rxg{grid-template-columns:repeat(2,minmax(0,1fr))!important}'+
'body.impr-raiox .nvt2{color:#141A2E!important;background:#fff!important;border:1px solid #DDE1EC}body.impr-raiox .nvt2.D{border-left:7px solid #E11D48}body.impr-raiox .nvt2.F{border-left:7px solid #0B8A62}body.impr-raiox .nvt2.D strong{color:#BE123C}body.impr-raiox .nvt2.F strong{color:#0B7A57}body.impr-raiox .nvt2 li{border-top-color:#DDE1EC}'+
'body.impr-raiox .dwrap{flex-wrap:nowrap!important}body.impr-raiox .rxs{break-after:avoid}body.impr-raiox .rxc,body.impr-raiox .nvc,body.impr-raiox .nvt2,body.impr-raiox .chart,body.impr-raiox .kpi,body.impr-raiox .nvg{break-inside:avoid}body.impr-raiox .rxc .nvb,body.impr-raiox .rxl .t{border:0}'+
/* resultado dos simulados */
'body.impr .spdash{zoom:.68;background:#fff!important;border:0!important;border-radius:0!important;padding:0!important;color:#141A2E!important;--sb:#fff;--sp:#fff;--sl:#D5DBE8;--sm:#5C6380;--sy:#9A6B00;--sbl:#1F6FB5}'+
'body.impr .spdash .sk,body.impr .spdash .sdp,body.impr .spdash .sdq,body.impr .spdash .sdat div,body.impr .spdash .sdchips div,body.impr .spdash .sdmini div{background:#fff!important;break-inside:avoid}'+
'body.impr .spdash h2,body.impr .spdash .sk b,body.impr .spdash .sdt b,body.impr .spdash .sdhb em,body.impr .spdash .sdhb span,body.impr .spdash .sdmr>span,body.impr .spdash .sdq span,body.impr .spdash .sdmini b,body.impr .spdash .spmpc b,body.impr .spdash .spmpc strong{color:#141A2E!important}'+
'body.impr .spdash .sdt i.ly{background:#e0a800}body.impr .spdash .sdt i.lb{background:#2f9bd8}body.impr .spdash em.up{color:#0B7A57}body.impr .spdash em.dn{color:#C62828}body.impr .spdash .sdhb i{background:#ECEFF6}'+
'body.impr .spdash .sdq>b,body.impr .spdash .sdat b,body.impr .spdash .sdchips b{filter:brightness(.68) saturate(1.3)}'+
'body.impr .spdash .spsvg .gr{stroke:#DDE1EC}body.impr .spdash .spgauge line{stroke:#141A2E!important}body.impr .spdash .spgauge circle,body.impr .spdash .spgauge .gv{fill:#141A2E!important}'+
'body.impr .spdash .sdk{grid-template-columns:repeat(5,minmax(0,1fr))!important}body.impr .spdash .c3{grid-column:span 3!important}body.impr .spdash .c4{grid-column:span 4!important}body.impr .spdash .c5{grid-column:span 5!important}body.impr .spdash .c8{grid-column:span 8!important}body.impr .spdash .msvs{grid-template-columns:repeat(6,minmax(0,1fr))!important}body.impr .spdash .sdhb.ms2{grid-template-columns:1fr 1fr!important}body.impr .spdash .sdmr{grid-template-columns:150px 1fr!important;break-inside:avoid}body.impr .spdash .mshm>i.vz{background:#fff!important}body.impr .spdash .sdrk>div{break-inside:avoid}'+
/* correção do simulado (janela) */
'body.impr-correcao>*{display:none!important}body.impr-correcao>.spdlg{display:block!important;zoom:.86;position:static!important;background:#fff!important;padding:0!important;overflow:visible!important}body.impr-correcao .spdlg .box{max-width:none!important;width:auto!important;border:0!important;border-radius:0!important;overflow:visible!important;max-height:none!important}body.impr-correcao .spdlg .bd{max-height:none!important;overflow:visible!important;padding:14px 0!important}body.impr-correcao .spdlg .top{background:#fff!important;color:#141A2E!important;padding:0 0 10px!important;border-bottom:4px solid #DDDD24!important}body.impr-correcao .spmat{break-after:avoid}'+
/* plano de estudos: só a semana */
'body.impr-plano #app>*:not(.phero):not(.pgrid):not(.plinha):not(.pvazio){display:none!important}body.impr-plano #app{zoom:.73;display:block!important}body.impr-plano .phero{background:#fff!important;color:#141A2E!important;padding:0 0 12px!important;margin:0 0 12px!important;border-radius:0!important;border:0!important;border-bottom:4px solid #DDDD24!important}body.impr-plano .phero::before,body.impr-plano .phero::after,body.impr-plano .pdec,body.impr-plano .pcard::before,body.impr-plano .pring,body.impr-plano .pstat,body.impr-plano .pcard footer{display:none!important}'+
'body.impr-plano .phero *{color:#141A2E!important}body.impr-plano .phero .pk{color:#3A8CCB!important}body.impr-plano .phero .pobs{background:#fff!important;border:1px solid #C9C92A}body.impr-plano .plinha{margin:0 0 10px!important}'+
'body.impr-plano .pgrid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:10px!important}body.impr-plano .pcard{break-inside:avoid;padding:10px 11px!important;opacity:1!important;background:#fff!important}body.impr-plano .pcard header{display:flex!important;margin-bottom:7px!important}body.impr-plano .pcard h3{font-size:16px!important}body.impr-plano .pcard .ico3d{width:28px!important;height:28px!important}body.impr-plano .pcard .pic{width:30px!important;height:30px!important}body.impr-plano .pcard .pbar{display:none!important}body.impr-plano .pit{background:#fff!important;padding:6px 8px!important}'+
'}';
  document.head.appendChild(css);
  var EST=null;
  function vis(s){var e=document.querySelector(s);return !!(e&&e.offsetParent!==null);}
  function tipo(){if(document.body.classList.contains('imprimindo'))return 'cronograma';if(document.querySelector('body>.spdlg'))return 'correcao';if(vis('#viewI .kpis'))return 'raiox';if(document.querySelector('.spdash'))return 'boletim';if(vis('.phero')&&document.querySelector('.pgrid,.pvazio'))return 'plano';return 'geral';}
  function antes(){if(EST)return;var r=document.documentElement,t=tipo();EST={tema:r.getAttribute('data-theme'),t:t};
    r.setAttribute('data-theme','light');if(t!=='cronograma')document.body.classList.add('impr','impr-'+t);
    var land=t==='cronograma'||(t==='geral'&&vis('.cgw')),p=document.createElement('style');p.id='imprPag';
    /* caixas de margem vazias: o navegador deixa de escrever título, endereço, data e página na folha */
    p.textContent='@page{size:A4 '+(land?'landscape':'portrait')+';margin:'+(land?8:10)+'mm;'+['top-left','top-center','top-right','bottom-left','bottom-center','bottom-right'].map(function(k){return '@'+k+'{content:""}';}).join('')+'}';
    document.head.appendChild(p);}
  function depois(){if(!EST)return;var e=EST;EST=null;if(e.tema)document.documentElement.setAttribute('data-theme',e.tema);
    document.body.classList.remove('impr','impr-'+e.t);var p=document.getElementById('imprPag');if(p)p.remove();}
  window.addEventListener('beforeprint',antes);window.addEventListener('afterprint',depois);
  window.imprimeTela=function(){window.print();};
  document.addEventListener('click',function(ev){var b=ev.target.closest&&ev.target.closest('[data-impr]');if(b){ev.preventDefault();window.print();}});
  document.addEventListener('keydown',function(ev){if((ev.ctrlKey||ev.metaKey)&&!ev.shiftKey&&!ev.altKey&&String(ev.key).toLowerCase()==='p'){var b=[].slice.call(document.querySelectorAll('[data-a="print"]')).filter(function(x){return x.offsetParent!==null;})[0];if(b){ev.preventDefault();b.click();}}});
})();
