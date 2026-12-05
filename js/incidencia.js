/* Corte por incidência no reagendamento do Plano de Estudos (turmas e mentoria individual).
   Tabela public.incidencia (materia, assunto, valor): número = questões da UFU 2020–2026 no Banco;
   'n' = novo no edital 2027 (prioridade, nunca corta); 'b' = base/pré-requisito (nunca corta);
   'p' = nunca corta (revisão, Redação, obras, língua estrangeira). Assunto sem linha na tabela = nunca corta.
   Assunto cortado = linha em plano_remarcado / m_plano_remarcado com semana NULL ("Fora do plano"). */
(function(){
  var MAPA=null;
  window.carregaIncid=async function(SB){if(MAPA)return MAPA;var M={};
    try{var r=await SB.from('incidencia').select('materia,assunto,valor');(r.data||[]).forEach(function(x){M[x.materia+'|'+x.assunto]=x.valor;});if(r.data&&r.data.length)MAPA=M;}catch(e){}
    return M;};
  window.incidVal=function(x){var v=MAPA&&MAPA[x.materia+'|'+x.assunto];return (v!=null&&/^\d+$/.test(v))?+v:(v||'p');};
  window.incidTxt=function(x){var v=incidVal(x);if(typeof v!=='number')return v==='n'?'novo no edital 2027':'';
    return v===0?'não caiu na UFU desde 2020':'caiu '+v+' vez'+(v>1?'es':'')+' na UFU desde 2020';};
  /* tira, um por vez, o assunto de menor incidência (empate: o que vem mais tarde no plano) até a disciplina caber */
  window.cortaDisc=function(P,ini,late,fut,planeja){var L=late.slice(),F=fut.slice(),cortes=[];
    for(;;){var C=L.concat(F).filter(function(x){return typeof incidVal(x)==='number'&&!P.feito.has(x.id);})
        .sort(function(a,b){return incidVal(a)-incidVal(b)||String(b.semana0).localeCompare(String(a.semana0))||b.id-a.id;});
      if(!C.length)return null;var x=C[0];cortes.push(x);L=L.filter(function(y){return y!==x;});F=F.filter(function(y){return y!==x;});
      var r=planeja(P,ini,L,F);if(r)return {r:r,cortes:cortes};}};
  var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});};
  window.htmlCortes=function(C){return '<div class="rcorte"><b>Para caber, '+(C.length>1?'estes '+C.length+' assuntos saem':'este assunto sai')+' do plano (os de menor incidência na UFU desde 2020):</b><ul>'+
    C.map(function(x){return '<li>'+esc(x.assunto)+' <small>'+esc(incidTxt(x))+'</small></li>';}).join('')+'</ul></div>';};
  window.htmlFora=function(P,podeDevolver,quem){if(!P.fora||!P.fora.length)return '';
    return '<section class="pfora"><h3>Retirados do plano de estudos <small>'+P.fora.length+' assunto'+(P.fora.length>1?'s':'')+'</small></h3><p>'+(quem||'Você')+' tirou estes assuntos do plano num reagendamento (desmarcados ao reagendar ou cortados por terem menor incidência na UFU). Eles não aparecem mais nas semanas. Se sobrar tempo, estude-os também e marque aqui.</p><ul>'+
      P.fora.map(function(x){var cor='#3A8CCB';try{var z=PMAT.find(function(q){return q[0]===x.materia;});if(z&&CORD[z[1]])cor=CORD[z[1]];}catch(e){}return '<li style="--c:'+cor+'"><label class="pit'+(P.feito.has(x.id)?' feito':'')+'"><input type="checkbox" data-id="'+x.id+'"'+(P.feito.has(x.id)?' checked':'')+'><span class="pck"></span><span class="ptx"><em>'+esc(x.materia)+(x.frente?' · '+esc(x.frente):'')+'</em><b>'+esc(x.assunto)+'</b><small>'+esc(incidTxt(x))+' · era da semana '+(P.sem.indexOf(x.semana0)+1||'')+'</small></span></label>'+
        (podeDevolver?'<button class="btn" data-devolve="'+x.id+'">Devolver ao plano</button>':'')+'</li>';}).join('')+'</ul></section>';};
  var css=document.createElement('style');css.textContent=
    '.rcorte{margin:8px 0 2px;padding:10px 12px;border-radius:12px;background:rgba(242,201,76,.12);border:1px solid rgba(242,201,76,.55);font-size:14px}.rcorte ul{margin:6px 0 0;padding-left:18px}.rcorte small{color:var(--muted,#8a94a6)}'+
    '.rciente{display:flex;gap:9px;align-items:flex-start;margin-top:8px;font-weight:600}.rciente input{margin-top:3px;width:18px;height:18px;flex:none}'+
    '.pfora{margin-top:16px;padding:16px 18px;border-radius:16px;border:1px dashed var(--line,#3a4256);background:var(--card,transparent)}.pfora h3{margin:0 0 4px;font-size:18px}.pfora h3 small{font-weight:500;color:var(--muted,#8a94a6);font-size:14px;margin-left:6px}.pfora>p{margin:0 0 10px;color:var(--muted,#8a94a6);font-size:14px}'+
    '.pfora ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:8px}.pfora li{display:flex;align-items:center;gap:8px;justify-content:space-between}.pfora li .pit{flex:1}.pfora .ptx small{display:block;color:var(--muted,#8a94a6)}';
  document.head.appendChild(css);
})();
