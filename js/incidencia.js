/* Corte por incidência no reagendamento do Plano de Estudos (turmas e assessoria individual).
   Tabela public.incidencia (materia, assunto, valor): número = questões da UFU 2020–2026 no Banco;
   'n' = novo no edital 2027 (prioridade, nunca corta); 'b' = base/pré-requisito (nunca corta);
   'p' = nunca corta (revisão, Redação, obras, língua estrangeira). Assunto sem linha na tabela = nunca corta.
   Assunto cortado = linha em plano_remarcado / m_plano_remarcado com semana NULL ("Fora do plano"). */
(function(){
  var MAPA=null,NIV={},GTX={};
  var esc=function(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});};
  window.carregaIncid=async function(SB){if(MAPA)return MAPA;var M={};
    try{var r=await SB.from('incidencia').select('materia,assunto,valor,grupo,nivel,gtxt');if(r.error)r=await SB.from('incidencia').select('materia,assunto,valor');
      (r.data||[]).forEach(function(x){var k=x.materia+'|'+x.assunto;M[k]=x.valor;if('nivel' in x){NIV[k]=x.nivel||'';if(x.gtxt)GTX[k]=x.gtxt;}});if(r.data&&r.data.length)MAPA=M;}catch(e){}
    return M;};
  /* ---------- Faixas de incidência para o aluno priorizar (Alta / Média), por disciplina ----------
     Conta das provas oficiais da UFU 2020–2026 no Banco (tabela incidencia). Como cada disciplina tem um volume diferente,
     a faixa é relativa à própria disciplina: Alta = o maior valor q (≥ 2) em que no máximo ~30% dos assuntos da disciplina
     têm q ou mais; Média = no máximo ~65% (≥ 2), ou 3+ vezes. Abaixo disso, sem etiqueta. 'n' = novo no edital 2027. */
  var FX=null;
  function corte(v,frac,min){var u=[];v.forEach(function(x){if(u.indexOf(x)<0)u.push(x);});u.sort(function(a,b){return a-b;});
    for(var i=0;i<u.length;i++){if(u[i]<min)continue;var c=v.filter(function(x){return x>=u[i];}).length;if(c<=frac*v.length)return u[i];}return null;}
  function faixas(){if(FX||!MAPA)return FX;var por={};Object.keys(MAPA).forEach(function(k){var v=MAPA[k];if(!/^\d+$/.test(v))return;var m=k.split('|')[0];(por[m]=por[m]||[]).push(+v);});
    FX={};Object.keys(por).forEach(function(m){var v=por[m],a=corte(v,0.30,2);if(a==null)a=Math.max.apply(null,v.concat([2]));var b=corte(v,0.65,2);b=Math.min(b==null?3:b,3);if(b>=a)b=Math.max(2,a-1);if(b>=a)b=null;FX[m]={a:a,b:b};});return FX;}
  /* Nível gravado na tabela (coluna nivel) = maior entre o do próprio assunto e o da UNIDADE DE ESTUDO (coluna grupo):
     o aluno estuda Análise combinatória inteira, então se a unidade cai muito, todos os subtópicos dela sobem de faixa.
     Áreas muito amplas (Química orgânica, Mecânica, Geometria plana, Fisiologia, Ecologia) ficam fragmentadas de propósito.
     Recalcular: _dev/sql/incidencia_grupos.sql. Sem a coluna, volta ao cálculo por assunto abaixo. */
  window.incidNivel=function(x){if(!MAPA)return null;var k=x.materia+'|'+x.assunto,v=MAPA[k];if(v==null)return null;
    if(k in NIV){if(NIV[k])return NIV[k];return v==='n'?'novo':null;}
    if(v==='n')return 'novo';if(!/^\d+$/.test(v))return null;
    var f=(faixas()||{})[x.materia];if(!f)return null;v=+v;return v>=f.a?'alta':(f.b!=null&&v>=f.b?'media':null);};
  window.incidTag=function(x){var n=incidNivel(x);if(!n)return '';var t=incidTxt(x),g=GTX[x.materia+'|'+x.assunto];if(g)t=g+(t?'. Este assunto: '+t:'');
    var R={alta:['Alta incidência','#E5484D'],media:['Média incidência','#E8A317'],novo:['Novo no edital','#3A8CCB']}[n];
    return '<span class="pinc pinc-'+n+'" style="--ic:'+R[1]+'" title="'+esc(t?t.charAt(0).toUpperCase()+t.slice(1):R[0])+'">'+R[0]+'</span>';};
  window.incidLegenda=function(){return '<div class="pleg" aria-label="Legenda de incidência"><span class="pinc pinc-alta" style="--ic:#E5484D">Alta incidência</span><span class="pinc pinc-media" style="--ic:#E8A317">Média incidência</span><span class="pinc pinc-novo" style="--ic:#3A8CCB">Novo no edital</span><small>nas provas da UFU de 2020 a 2026: priorize esses assuntos ao estudar e ao reagendar</small></div>';};
  (function(){var st=document.createElement('style');st.textContent='.pinc{display:inline-flex;align-items:center;gap:5px;margin-top:4px;width:max-content;padding:2px 8px 2px 7px;border-radius:999px;font:700 11.5px/1.35 var(--body,system-ui);color:var(--ic);background:color-mix(in srgb,var(--ic) 13%,transparent);border:1px solid color-mix(in srgb,var(--ic) 38%,transparent);letter-spacing:.01em;white-space:nowrap}.pinc::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--ic)}.pit.feito .pinc{opacity:.55}.pleg{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 14px}.pleg .pinc{margin:0}.pleg small{color:var(--muted);font-size:12.5px}.ritens .pinc{margin:3px 0 0}';document.head.appendChild(st);})();
  window.incidVal=function(x){var v=MAPA&&MAPA[x.materia+'|'+x.assunto];return (v!=null&&/^\d+$/.test(v))?+v:(v||'p');};
  window.incidTxt=function(x){var v=incidVal(x);if(typeof v!=='number')return v==='n'?'novo no edital 2027':'';
    return v===0?'não caiu na UFU desde 2020':'caiu '+v+' vez'+(v>1?'es':'')+' na UFU desde 2020';};
  /* tira, um por vez, o assunto de menor incidência (primeiro os sem etiqueta, depois Média, por último Alta da unidade) (empate: o que vem mais tarde no plano) até a disciplina caber */
  window.cortaDisc=function(P,ini,late,fut,planeja){var L=late.slice(),F=fut.slice(),cortes=[];
    for(;;){var C=L.concat(F).filter(function(x){return typeof incidVal(x)==='number'&&!P.feito.has(x.id);})
        .sort(function(a,b){var rk=function(x){return {alta:2,media:1}[incidNivel(x)]||0;};return rk(a)-rk(b)||incidVal(a)-incidVal(b)||String(b.semana0).localeCompare(String(a.semana0))||b.id-a.id;});
      if(!C.length)return null;var x=C[0];cortes.push(x);L=L.filter(function(y){return y!==x;});F=F.filter(function(y){return y!==x;});
      var r=planeja(P,ini,L,F);if(r)return {r:r,cortes:cortes};}};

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
