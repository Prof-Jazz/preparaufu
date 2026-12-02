/* PREPARA UFU — Gamificação (troféus) e gráfico de Simulados. Carregado por menu.js em todas as páginas.
   Tudo é calculado no Supabase (trofeus_calc / trofeus_checar). Aqui só se lê:
   - meus_trofeus(p_email)        catálogo + conquista + progresso (tela Minhas Conquistas)
   - trofeus_conquistados(p_email) só os conquistados (miniaturas do cabeçalho, avisos)
   - trofeus_vistos()             o aluno marca os avisos como vistos
   window.Gami = {tela, mini, simGraf, alvo, nomeTrofeu, img} */
(function(){
  if(window.Gami)return;
  var EXEMPLO='exemplo@preparaufu.com.br';
  var CATS=[
    ['chama','Chama Acesa','Dias seguidos com pelo menos uma sessão válida (10 min ou mais) na Sala de Estudos. Um dia de folga por semana não quebra a sequência.'],
    ['ampulheta','Ampulheta','Horas cronometradas na Sala de Estudos (até 10 h por dia).'],
    ['escalada','Escalada','Questões resolvidas no Banco de Questões, na Sala de Estudos e nos simulados.'],
    ['brasoes','Brasões','Domínio por disciplina: taxa de acerto com um mínimo de questões. E acertos seguidos no Banco.'],
    ['fenix','Fênix','Viradas no Caderno de Erros: a questão que você errou e depois acertou na revisão.'],
    ['campus','Rumo ao Campus','Semanas do Plano de Estudos concluídas.'],
    ['diad','Dia D','Simulados: completo vale 3 pontos, microsimulado vale 1.'],
    ['aulas','Primeira Fila','Videoaulas de Minhas Aulas assistidas (80% do vídeo ou mais), aula ao vivo e fórum.'],
    ['evolucao','Melhor que Ontem','Evolução da sua taxa de acerto.'],
    ['boasvindas','Boas-vindas','Os primeiros passos na plataforma.'],
    ['secreto','Baú Secreto','Conquistas escondidas. Descubra estudando.']];
  var ART={'Matemática':'da Matemática','Física':'da Física','Química':'da Química','Biologia':'da Biologia','História':'da História','Geografia':'da Geografia',
    'Português':'da Língua Portuguesa','Literatura':'da Literatura','Filosofia':'da Filosofia','Sociologia':'da Sociologia','Redação':'da Redação',
    'Inglês':'do Inglês','Espanhol':'do Espanhol','Francês':'do Francês'};
  var UNID={chama:['dia','dias'],ampulheta:['h','h'],escalada:['questão','questões'],fenix:['virada','viradas'],campus:['semana','semanas'],diad:['ponto','pontos'],aulas:['aula','aulas']};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function img(id,g){return '/img/trofeus/'+(g?'512':'256')+'/'+id+'.webp';}
  function dataBR(t){var d=new Date(t);return String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0')+'/'+d.getFullYear();}
  function ss(k){try{return sessionStorage.getItem(k);}catch(e){return null;}}
  function nomeTrofeu(t){if(t.cat==='brasoes'&&t.por_disc&&t.disc)return t.nome+' '+(ART[t.disc]||('de '+t.disc));
    if(t.id==='campus-mapa'&&t.disc)return 'Mapa de '+(t.disc==='Português'?'Língua Portuguesa':t.disc);return t.nome;}
  /* quem está sendo visto: o próprio aluno, o aluno do "Ver como aluno" ou o mentorado aberto pelo admin */
  function alvo(){var ex=ss('bqufu-exemplo');if(ex){try{var v=JSON.parse(ss('bqufu-ver')||'null');if(v&&v.email)return {email:v.email,nome:v.nome||'',ver:true};}catch(e){}return {email:EXEMPLO,nome:'Aluno exemplo',ver:true};}
    if(ss('bqufu-mentoria-puro')){try{var m=JSON.parse(ss('bqufu-mentoria-ver')||'null');if(m&&m.email)return {email:m.email,nome:m.nome||'',ver:true};}catch(e){}}
    return null;}

  var CSS='\
.gm-chip{display:inline-flex;align-items:center;gap:7px;padding:4px 10px 4px 12px;border-radius:999px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.08);color:#fff;font:700 13px var(--body,system-ui);cursor:pointer;flex:none;max-width:46vw;text-decoration:none;white-space:nowrap}\
.gm-chip:hover{background:rgba(255,255,255,.16)}.gm-chip .nm{overflow:hidden;text-overflow:ellipsis;max-width:150px}\
.gm-chip .ics{display:inline-flex}.gm-chip .ics img{width:26px;height:26px;margin-left:-6px;filter:drop-shadow(0 1px 2px rgba(0,0,0,.4))}.gm-chip .ics img:first-child{margin-left:0}\
.gm-chip .mais{font-size:12px;font-weight:800;opacity:.9}\
@media(max-width:700px){.gm-chip .nm{display:none}.gm-chip{padding:3px 8px}.gm-chip .ics img:nth-child(3){display:none}}\
.gm-toasts{position:fixed;right:18px;top:92px;z-index:80;display:flex;flex-direction:column;gap:10px;align-items:flex-end;pointer-events:none}\
.gm-toast{pointer-events:auto;display:flex;align-items:center;gap:12px;max-width:360px;padding:12px 16px 12px 12px;border-radius:16px;background:var(--card,#151C2E);color:var(--ink,#EEF0F7);border:1px solid var(--line,#262E46);box-shadow:0 12px 32px rgba(0,0,0,.28);font:14px var(--body,system-ui);animation:gmIn .35s ease-out}\
.gm-toast img{width:52px;height:52px;flex:none}.gm-toast b{display:block;font-size:14.5px}.gm-toast small{display:block;color:var(--muted,#9AA1BD);margin-top:2px}\
.gm-toast .x{border:0;background:none;color:var(--muted,#9AA1BD);font-size:18px;cursor:pointer;margin-left:4px}.gm-toast a{color:#3A8CCB;font-weight:700;text-decoration:none}\
@keyframes gmIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}\
.gm-hero{display:flex;gap:18px;align-items:center;padding:22px 24px;border-radius:22px;background:linear-gradient(120deg,#2b1055 0%,#7b2ff7 45%,#f107a3 85%,#ffb347 130%);color:#fff;box-shadow:0 14px 40px rgba(123,47,247,.28);margin-bottom:16px}\
.gm-hero h2{margin:0 0 4px;font:900 27px var(--display,inherit);letter-spacing:-.4px}.gm-hero p{margin:0;opacity:.92;font-size:14.5px}\
.gm-hero .big{width:78px;height:78px;flex:none}\
.gm-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:18px}\
.gm-kpi{border-radius:16px;padding:14px;color:#fff;display:flex;flex-direction:column;gap:2px}.gm-kpi b{font:900 26px var(--display,inherit)}.gm-kpi span{font-size:12.5px;font-weight:700;opacity:.92}\
.gm-cat{margin:0 0 22px}.gm-cat h3{margin:0 0 2px;font:900 19px var(--display,inherit)}.gm-cat>p{margin:0 0 12px;color:var(--muted,#9AA1BD);font-size:13.5px}\
.gm-cat .aviso{padding:10px 14px;border-radius:12px;background:var(--soft,rgba(127,127,127,.1));font-size:13.5px;margin-bottom:10px}\
.gm-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}\
.gm-card{display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px;padding:16px 12px 14px;border-radius:18px;background:var(--card,#151C2E);border:1px solid var(--line,#262E46);min-height:252px;cursor:pointer;font:inherit;color:inherit}\
.gm-card.ok{border-color:rgba(242,200,17,.55);box-shadow:0 6px 20px rgba(242,200,17,.12)}\
.gm-card img{width:96px;height:96px}.gm-card.no img{filter:grayscale(1);opacity:.42}\
.gm-card b{font-size:14.5px;line-height:1.25}.gm-card small{color:var(--muted,#9AA1BD);font-size:12px;line-height:1.35}\
.gm-bar{width:100%;height:7px;border-radius:99px;background:var(--soft,rgba(127,127,127,.15));overflow:hidden;margin-top:auto}.gm-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#f7b733,#fc4a1a)}\
.gm-card .q{font-size:12px;font-weight:700;color:var(--muted,#9AA1BD)}.gm-card.ok .q{color:#C9A227}\
.gm-dlg{position:fixed;inset:0;z-index:90;background:rgba(5,10,20,.6);display:grid;place-items:center;padding:16px}\
.gm-dlg .bx{width:min(420px,100%);border-radius:24px;background:var(--card,#151C2E);color:var(--ink,#EEF0F7);border:1px solid var(--line,#262E46);padding:24px;text-align:center}\
.gm-dlg img{width:220px;height:220px;max-width:70vw}.gm-dlg.no img{filter:grayscale(1);opacity:.45}.gm-dlg h3{margin:6px 0 4px;font:900 22px var(--display,inherit)}.gm-dlg p{margin:4px 0;color:var(--muted,#9AA1BD)}\
.gm-dlg button{margin-top:14px;border:0;border-radius:12px;padding:10px 18px;background:#3A8CCB;color:#fff;font:700 14px var(--body,system-ui);cursor:pointer}\
.gm-mini{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.gm-mini .ics{display:flex;gap:4px;flex-wrap:wrap}.gm-mini img{width:44px;height:44px}\
.gm-sim{border-radius:20px;padding:18px;background:var(--card,#151C2E);border:1px solid var(--line,#262E46)}\
.gm-sim .chips{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 10px}.gm-sim .chips button{border:1px solid var(--line,#262E46);background:var(--soft,transparent);color:inherit;border-radius:999px;padding:5px 11px;font:700 12px var(--body,system-ui);cursor:pointer}\
.gm-sim .chips button.on{background:linear-gradient(135deg,#7b2ff7,#f107a3);border-color:transparent;color:#fff}\
.gm-sim svg{width:100%;height:auto;display:block}.gm-sim .leg{display:flex;gap:16px;font-size:12px;color:var(--muted,#9AA1BD);margin-top:6px;flex-wrap:wrap}.gm-sim .leg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}\
@media(max-width:1100px){.gm-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}\
@media(max-width:760px){.gm-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.gm-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.gm-card{min-height:230px}.gm-card img{width:80px;height:80px}.gm-hero{flex-direction:column;text-align:center}}';
  function css(){if(document.getElementById('gmCss'))return;var s=document.createElement('style');s.id='gmCss';s.textContent=CSS;document.head.appendChild(s);}

  async function dados(email){var r=await SB.rpc('meus_trofeus',email?{p_email:email}:{});if(r.error)throw r.error;return r.data||[];}
  function progresso(t){
    if(t.conquistado)return 'Conquistado em '+dataBR(t.conquistado);
    var v=+t.valor||0,a=+t.alvo||0,u=UNID[t.cat];
    if(t.id==='chama-escudo')return 'Acontece quando a folga salva a sua sequência';
    if(t.id==='chama-semana-brilhante')return v+' de 5 dias nesta semana';
    if(t.id==='ampulheta-palavra')return String(v).replace('.',',')+' h de '+String(a).replace('.',',')+' h nesta semana';
    if(t.cat==='brasoes'&&t.por_disc){var p={1:60,2:65,3:70,4:75,5:80}[t.nivel]||60;return v>=a?'Já tem '+v+' questões: falta chegar a '+p+'% de acerto':'Faltam '+(a-v)+' questões (com '+p+'% de acerto)';}
    if(['mira-certeira','olho-de-aguia','imparavel'].indexOf(t.id)>=0)return 'Sua melhor sequência: '+v+' · faltam '+Math.max(0,a-v);
    if(t.id==='campus-mapa'||t.id==='campus-edital-zerado')return v+' de '+a+' assuntos marcados';
    if(u&&a>1){var f=Math.max(0,Math.ceil((a-v)*10)/10);return 'Faltam '+String(f).replace('.',',')+' '+(t.cat==='ampulheta'?'h':(f===1?u[0]:u[1]));}
    return '';}
  function pct(t){if(t.conquistado)return 100;var v=+t.valor||0,a=+t.alvo||0;if(!a||a<=1)return 0;return Math.max(0,Math.min(100,Math.round(100*v/a)));}
  function cartao(t,i){var sec=t.secreto&&!t.conquistado,ok=!!t.conquistado;
    var nome=sec?'Conquista secreta':nomeTrofeu(t),meta=sec?'Continue estudando para descobrir.':t.meta;
    return '<button type="button" class="gm-card '+(ok?'ok':'no')+'" data-i="'+i+'"><img loading="lazy" src="'+img(sec?'secreto-bau':t.id)+'" alt=""><b>'+esc(nome)+'</b><small>'+esc(meta||'')+'</small>'+
      (sec?'':'<span class="gm-bar"><i style="width:'+pct(t)+'%"></i></span><span class="q">'+esc(progresso(t))+'</span>')+'</button>';}

  /* Tela "Minhas Conquistas" (aluno) ou ficha de troféus do aluno (equipe) */
  async function tela(el,op){op=op||{};css();el.innerHTML='<p class="pend">Carregando as conquistas…</p>';
    var L;try{L=await dados(op.email||null);}catch(e){el.innerHTML='<p class="pend">Não foi possível carregar: '+esc(e.message)+'</p>';return;}
    var tot=L.filter(function(t){return t.conquistado;}).length,cats={};L.forEach(function(t){(cats[t.cat]=cats[t.cat]||[]).push(t);});
    var tp=L.length?L[0].tem_plano:true,ult=L.filter(function(t){return t.conquistado;}).sort(function(a,b){return new Date(b.conquistado)-new Date(a.conquistado);})[0];
    var catOk=CATS.filter(function(c){return (cats[c[0]]||[]).some(function(t){return t.conquistado;});}).length;
    var h=(op.semHero?'':'<div class="gm-hero"><img class="big" src="'+img(ult?ult.id:'secreto-bau',1)+'" alt=""><div><h2>'+esc(op.titulo||'Minhas Conquistas')+'</h2><p>'+(op.sub||'Cada troféu marca um passo da sua preparação. Os coloridos você já conquistou; os cinzas mostram o que falta.')+'</p></div></div>')+
      '<div class="gm-kpis"><div class="gm-kpi" style="background:linear-gradient(135deg,#f7b733,#fc4a1a)"><b>'+tot+'</b><span>troféus conquistados</span></div>'+
      '<div class="gm-kpi" style="background:linear-gradient(135deg,#7b2ff7,#f107a3)"><b>'+catOk+' de '+CATS.length+'</b><span>categorias iniciadas</span></div>'+
      '<div class="gm-kpi" style="background:linear-gradient(135deg,#2563eb,#06b6d4)"><b>'+(ult?esc(nomeTrofeu(ult)):'—')+'</b><span>conquista mais recente</span></div>'+
      '<div class="gm-kpi" style="background:linear-gradient(135deg,#059669,#84cc16)"><b>'+L.filter(function(t){return !t.conquistado&&!t.secreto&&pct(t)>=60;}).length+'</b><span>quase lá (60% ou mais)</span></div></div>';
    var idx=[];
    CATS.forEach(function(c){var T=(cats[c[0]]||[]).slice();if(c[0]==='brasoes')T.sort(function(a,b){return (a.por_disc===b.por_disc?0:a.por_disc?-1:1)||String(a.disc).localeCompare(String(b.disc))||a.ordem-b.ordem;});
      h+='<section class="gm-cat"><h3>'+c[1]+'</h3><p>'+c[2]+'</p>';
      if(c[0]==='campus'&&!tp)h+='<div class="aviso">Disponível com o Plano de Estudos.</div>';
      if(c[0]==='brasoes'&&!T.some(function(t){return t.por_disc;}))h+='<div class="aviso">Os brasões de cada disciplina aparecem quando você começa a resolver questões dela.</div>';
      if(c[0]==='campus'&&!tp){T=[{id:'campus-1-mala',cat:'campus',nome:'Mala Pronta',meta:'1 semana do Plano de Estudos concluída'},{id:'campus-5-portao',cat:'campus',nome:'Portão da Universidade',meta:'19 semanas do plano concluídas'},{id:'campus-edital-zerado',cat:'campus',nome:'Edital Zerado',meta:'Plano de Estudos inteiro concluído'}];}
      h+='<div class="gm-grid">'+T.map(function(t){idx.push(t);return cartao(t,idx.length-1);}).join('')+'</div></section>';});
    el.innerHTML=h;
    el.querySelectorAll('.gm-card').forEach(function(b){b.onclick=function(){detalhe(idx[+b.dataset.i]);};});}
  function detalhe(t){var sec=t.secreto&&!t.conquistado;var d=document.createElement('div');d.className='gm-dlg'+(t.conquistado?'':' no');
    d.innerHTML='<div class="bx" role="dialog" aria-modal="true"><img src="'+img(sec?'secreto-bau':t.id,1)+'" alt=""><h3>'+esc(sec?'Conquista secreta':nomeTrofeu(t))+'</h3><p>'+esc(sec?'Continue estudando para descobrir.':t.meta||'')+'</p>'+(sec?'':'<p><b>'+esc(progresso(t))+'</b></p>')+'<button type="button">Fechar</button></div>';
    d.onclick=function(e){if(e.target===d||e.target.tagName==='BUTTON')d.remove();};document.body.appendChild(d);}

  /* resumo compacto (dashboards): contador + troféus de nível mais alto */
  async function mini(el,op){op=op||{};css();try{var r=await SB.rpc('trofeus_conquistados',op.email?{p_email:op.email}:{});var L=(r.data||[]).slice().sort(function(a,b){return b.nivel-a.nivel||new Date(b.em)-new Date(a.em);});
      el.innerHTML='<div class="gm-mini"><b style="font-size:22px">'+L.length+'</b><span>troféus conquistados</span><span class="ics">'+L.slice(0,8).map(function(t){return '<img src="'+img(t.id)+'" title="'+esc(nomeTrofeu({id:t.id,cat:t.cat,nome:t.nome,disc:t.disc,por_disc:!!t.disc}))+'" alt="">';}).join('')+'</span>'+(op.link?'<a href="'+op.link+'" style="margin-left:auto;font-weight:700;color:#3A8CCB;text-decoration:none">Ver todas as conquistas</a>':'')+'</div>';}
    catch(e){el.innerHTML='';}}

  /* gráfico de evolução dos simulados (degradê) */
  var CORD={'Total':'#f107a3','Matemática':'#fc4a1a','Física':'#2563eb','Química':'#7b2ff7','Biologia':'#16a34a','Português':'#e11d48','Literatura':'#db2777','História':'#b45309','Geografia':'#65a30d','Filosofia':'#64748b','Sociologia':'#ca8a04','Inglês':'#0891b2','Espanhol':'#0891b2','Francês':'#0891b2'};
  async function simGraf(el,op){op=op||{};css();el.innerHTML='<div class="gm-sim"><p class="pend">Carregando os simulados…</p></div>';
    var q=SB.from('simulados').select('*').order('inicio');if(op.email)q=q.eq('email',op.email);
    var r=await q;var S=(r.data||[]).filter(function(s){return s.questoes>0;});
    if(!S.length){el.innerHTML='<div class="gm-sim"><b>Evolução nos simulados</b><p class="pend" style="margin:8px 0 0">'+(op.vazio||'Nenhum simulado registrado ainda.')+'</p></div>';return;}
    var ds=['Total'];S.forEach(function(s){Object.keys(s.disc||{}).forEach(function(k){if(ds.indexOf(k)<0&&(s.disc[k].q|0)>0)ds.push(k);});});
    var sel='Total';
    function desenha(){var P=S.map(function(s){var q,a;if(sel==='Total'){q=s.questoes;a=s.acertos;}else{var x=(s.disc||{})[sel];q=x?x.q|0:0;a=x?x.a|0:0;}return q?{s:s,p:100*a/q,q:q,a:a}:null;}).filter(Boolean);
      var W=760,H=280,L=44,Rm=16,T=18,B=40,n=P.length,iw=W-L-Rm,ih=H-T-B;
      var X=function(i){return L+(n<=1?iw/2:iw*i/(n-1));},Y=function(p){return T+ih*(1-p/100);};
      var line=P.map(function(p,i){return (i?'L':'M')+X(i).toFixed(1)+' '+Y(p.p).toFixed(1);}).join(' ');
      var area=n?line+' L'+X(n-1).toFixed(1)+' '+(T+ih)+' L'+X(0).toFixed(1)+' '+(T+ih)+' Z':'';
      var med=P.reduce(function(t,p){return t+p.p;},0)/(n||1);
      var g='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Evolução da taxa de acerto nos simulados"><defs>'+
        '<linearGradient id="gmL" x1="0" x2="1"><stop offset="0" stop-color="#06b6d4"/><stop offset=".45" stop-color="#7b2ff7"/><stop offset=".8" stop-color="#f107a3"/><stop offset="1" stop-color="#ffb347"/></linearGradient>'+
        '<linearGradient id="gmA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7b2ff7" stop-opacity=".45"/><stop offset=".6" stop-color="#f107a3" stop-opacity=".16"/><stop offset="1" stop-color="#f107a3" stop-opacity="0"/></linearGradient></defs>';
      [0,25,50,75,100].forEach(function(v){g+='<line x1="'+L+'" x2="'+(W-Rm)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="currentColor" stroke-opacity=".1"/><text x="'+(L-8)+'" y="'+(Y(v)+4)+'" text-anchor="end" font-size="11" fill="currentColor" fill-opacity=".55">'+v+'%</text>';});
      g+='<line x1="'+L+'" x2="'+(W-Rm)+'" y1="'+Y(med)+'" y2="'+Y(med)+'" stroke="#f7b733" stroke-dasharray="5 5" stroke-opacity=".8"/>';
      if(n)g+='<path d="'+area+'" fill="url(#gmA)"/><path d="'+line+'" fill="none" stroke="url(#gmL)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>';
      P.forEach(function(p,i){var c=p.s.tipo==='completo'?'#f107a3':'#06b6d4';var d=new Date(p.s.inicio);
        g+='<circle cx="'+X(i)+'" cy="'+Y(p.p)+'" r="'+(p.s.tipo==='completo'?7:5.5)+'" fill="'+c+'" stroke="#fff" stroke-width="2"><title>'+esc((p.s.titulo||(p.s.tipo==='completo'?'Simulado completo':'Microsimulado'))+' · '+dataBR(p.s.inicio)+' · '+p.a+'/'+p.q+' ('+Math.round(p.p)+'%)')+'</title></circle>'+
           '<text x="'+X(i)+'" y="'+(Y(p.p)-12)+'" text-anchor="middle" font-size="11.5" font-weight="800" fill="currentColor">'+Math.round(p.p)+'%</text>';
        if(n<=12||i%Math.ceil(n/12)===0)g+='<text x="'+X(i)+'" y="'+(H-14)+'" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".6">'+String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0')+'</text>';});
      g+='</svg>';
      var ult=P[n-1],pri=P[0],dv=n>1?Math.round(ult.p-pri.p):0;
      el.querySelector('.gm-plot').innerHTML=g+'<div class="leg"><span><i style="background:#f107a3"></i>Simulado completo</span><span><i style="background:#06b6d4"></i>Microsimulado</span><span><i style="background:#f7b733;border-radius:2px;height:3px;width:14px"></i>Média '+Math.round(med)+'%</span>'+(n>1?'<span style="margin-left:auto;font-weight:800;color:'+(dv>=0?'#16a34a':'#e11d48')+'">'+(dv>=0?'+':'')+dv+' pontos percentuais desde o primeiro</span>':'')+'</div>';
      el.querySelectorAll('.chips button').forEach(function(b){b.classList.toggle('on',b.dataset.d===sel);});}
    el.innerHTML='<div class="gm-sim"><div style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:8px"><b style="font:900 17px var(--display,inherit)">'+esc(op.titulo||'Evolução nos simulados')+'</b><small style="color:var(--muted,#9AA1BD)">taxa de acerto em cada simulado</small></div>'+
      '<div class="chips">'+ds.map(function(d){return '<button type="button" data-d="'+esc(d)+'">'+esc(d)+'</button>';}).join('')+'</div><div class="gm-plot"></div></div>';
    el.querySelectorAll('.chips button').forEach(function(b){b.onclick=function(){sel=b.dataset.d;desenha();};});desenha();}

  /* cabeçalho: nome + 3 troféus mais altos + "+N" → Minhas Conquistas */
  async function chip(ctx){var hd=document.querySelector('body>header');if(!hd)return;
    var a=alvo(),email=a?a.email:ctx.email,nome=a?a.nome:'';
    if(ctx.staff&&!a)return;
    var r=await SB.rpc('trofeus_conquistados',a?{p_email:email}:{});if(r.error)return;var L=(r.data||[]).slice();
    if(!nome){try{var n=await SB.rpc('meu_nome');nome=(n&&n.data)||'';}catch(e){}}
    var prim=String(nome||'').trim().split(/\s+/)[0]||'Você';
    L.sort(function(x,y){return y.nivel-x.nivel||new Date(y.em)-new Date(x.em);});
    var old=document.getElementById('gmChip');if(old)old.remove();
    var c=document.createElement('div');c.id='gmChip';c.className='gm-chip';c.setAttribute('role','link');c.tabIndex=0;c.title='Minhas Conquistas';c.onclick=function(){if(location.pathname.indexOf('/estudos/')===0){location.hash='#conquistas';}else location.href='/estudos/#conquistas';};c.onkeydown=function(e){if(e.key==='Enter')c.onclick();};
    c.innerHTML='<span class="nm">'+esc(prim)+'</span>'+(L.length?'<span class="ics">'+L.slice(0,3).map(function(t){return '<img src="'+img(t.id)+'" alt="">';}).join('')+'</span>'+(L.length>3?'<span class="mais">+'+(L.length-3)+'</span>':''):'<span class="mais">0 troféus</span>');
    var nav=hd.querySelector('nav.tabs');if(nav)nav.insertBefore(c,nav.firstChild);else hd.appendChild(c);
    return L;}

  /* avisos: um resumo na 1ª vez (troféus retroativos ou vários de uma vez) ou "Nova conquista: X" */
  var mostrados={};
  function caixa(){var b=document.getElementById('gmToasts');if(!b){b=document.createElement('div');b.id='gmToasts';b.className='gm-toasts';document.body.appendChild(b);}return b;}
  function toast(icone,tit,sub){var b=caixa(),t=document.createElement('div');t.className='gm-toast';t.setAttribute('role','status');
    t.innerHTML='<img src="'+img(icone)+'" alt=""><div><b>'+esc(tit)+'</b><small>'+sub+'</small></div><button class="x" aria-label="Fechar">×</button>';
    t.querySelector('.x').onclick=function(){t.remove();};b.appendChild(t);setTimeout(function(){t.remove();},12000);}
  async function avisos(ctx){if(ctx.staff||alvo())return;
    var r=await SB.rpc('trofeus_conquistados');if(r.error)return;var L=r.data||[];
    var novos=L.filter(function(t){return !t.visto&&!mostrados[t.id+'|'+t.disc];});if(!novos.length)return;
    novos.forEach(function(t){mostrados[t.id+'|'+t.disc]=1;});
    if(novos.some(function(t){return t.retro;})||novos.length>3){var top=L.slice().sort(function(a,b){return b.nivel-a.nivel;})[0];
      toast(top.id,'Você já conquistou '+L.length+(L.length===1?' troféu!':' troféus!'),'<a href="/estudos/#conquistas">Ver minhas conquistas</a>');}
    else novos.forEach(function(t){toast(t.id,'Nova conquista: '+nomeTrofeu({id:t.id,cat:t.cat,nome:t.nome,disc:t.disc,por_disc:!!t.disc}),'<a href="/estudos/#conquistas">Ver minhas conquistas</a>');});
    await SB.rpc('trofeus_vistos');if(novos.length)chip(ctx);}

  async function inicia(ctx){css();try{await chip(ctx);}catch(e){}
    if(!ctx.staff){setTimeout(function(){avisos(ctx).catch(function(){});},2500);setInterval(function(){if(!document.hidden)avisos(ctx).catch(function(){});},60000);}
    var exAnt=ss('bqufu-exemplo')+'|'+ss('bqufu-ver')+'|'+ss('bqufu-mentoria-ver');
    setInterval(function(){var e=ss('bqufu-exemplo')+'|'+ss('bqufu-ver')+'|'+ss('bqufu-mentoria-ver');if(e!==exAnt){exAnt=e;var c=document.getElementById('gmChip');if(c)c.remove();chip(ctx).catch(function(){});}},1500);}

  window.Gami={tela:tela,mini:mini,simGraf:simGraf,alvo:alvo,nomeTrofeu:nomeTrofeu,img:img,inicia:inicia,css:css,cats:CATS};
})();
