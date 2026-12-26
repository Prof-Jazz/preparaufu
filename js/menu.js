/* Menu híbrido do PREPARA UFU: lateral com abas (Estudar · Organizar · Acompanhar · Equipe) + barra de cima.
   Um arquivo só para o site inteiro: os itens apontam para as páginas e, dentro de cada página, acionam as abas que ela já tem. */
(function(){
  var MYV=(document.currentScript&&(document.currentScript.src.split('?v=')[1]||''))||String(Date.now());
  var ADMIN='jesrrael.santos@gmail.com';
  var PG=(location.pathname.split('/')[1]||'').toLowerCase();
  var IC={
    sala:'<path d="M12 7v5l3 2"/><circle cx="12" cy="12" r="8"/>',
    apoio:'<path d="M4 5h11a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9l-4 3v-3H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/><path d="M17 9h3a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2h-1v3l-4-3h-3a2 2 0 0 1-2-2v-1"/>',
    cad:'<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/><path d="M10 8l3 3M13 8l-3 3"/>',
    banco:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 9h8M8 13h8M8 17h5"/>',
    aulas:'<rect x="3" y="5" width="18" height="13" rx="3"/><path d="M10 9l5 2.5-5 2.5z"/>',
    mat:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    agenda:'<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/>',
    crono:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M4 9h16M9 9v11M14 9v11"/>',
    plano:'<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2"/>',
    perfil:'<circle cx="12" cy="8" r="4"/><path d="M4 20a8 8 0 0 1 16 0"/>',
    duv:'<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01"/>',
    conq:'<circle cx="12" cy="9" r="6"/><path d="M8.5 14 7 22l5-3 5 3-1.5-8"/>',
    sim:'<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/><circle cx="17" cy="17" r="0"/>',
    rank:'<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4"/>',
    dash:'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    ini:'<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
    enc:'<path d="M17 20v-2a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M21 20v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    turma:'<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
    alunos:'<path d="M16 20v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
    cadastro:'<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h4"/>',
    ver:'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    den:'<path d="M4 21V4h11l-1 4 6 0-2 6H4"/>',
    ment:'<circle cx="12" cy="8" r="4"/><path d="M6 21v-1a6 6 0 0 1 12 0v1"/><path d="M17 4l2-2M19 6h2"/>',
    livro:'<path d="M2 5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v15a2 2 0 0 0-2-2H2z"/><path d="M22 5a2 2 0 0 0-2-2h-6a2 2 0 0 0-2 2v15a2 2 0 0 1 2-2h8z"/>',
    troca:'<path d="M7 4 3 8l4 4"/><path d="M3 8h13a4 4 0 0 1 4 4"/><path d="m17 20 4-4-4-4"/><path d="M21 16H8a4 4 0 0 1-4-4"/>',
    lock:'<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'
  };
  var GI={Estudar:'livro',Organizar:'agenda',Progresso:'dash',Equipe:'enc',Assessoria:'ment'};
  var TOPO=PG==='bancodequestoes';
  function mini(){try{var v=localStorage.getItem('bqufu-menu-mini-'+PG);return v==='1';}catch(e){return false;}}
  function svg(k){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(IC[k]||'')+'</svg>';}
  function ss(k,v){try{if(v===undefined)return sessionStorage.getItem(k);if(v===null)sessionStorage.removeItem(k);else sessionStorage.setItem(k,v);}catch(e){return null;}}

  async function papel(email){
    var ck='bqufu-menu-'+email,c=null;try{c=JSON.parse(ss(ck)||'null');}catch(e){}
    if(c&&Date.now()-c.t<10*60000)return c.r;
    var r={adm:email===ADMIN,staff:false,asse:false,ment:false,turma:true,rec:[]};
    try{
      var x=await Promise.all([SB.rpc('meu_papel'),SB.rpc('is_assessoria'),SB.rpc('minhas_areas')]);
      r.staff=r.adm||(x[0]&&x[0].data==='assessor');r.asse=!!(x[1]&&x[1].data);
      var a=x[2]&&x[2].data;if(a&&!r.adm){r.ment=!!a.mentoria;r.turma=a.turma!==false;}
      if(!r.asse&&!r.staff&&!r.ment){var y=await SB.rpc('meus_recursos');r.rec=(y&&y.data)||[];}
    }catch(e){}
    ss(ck,JSON.stringify({t:Date.now(),r:r}));return r;}

  function itens(r){
    var ex=r.staff&&!!ss('bqufu-exemplo');            // equipe no modo "Ver como aluno"
    var al=!r.staff||ex;                               // enxerga o menu de aluno
    var mt=al&&r.ment&&!ex,ass=ex||r.asse||r.ment;    // aluno / tem Assessoria
    var rec=function(k){return ass||r.rec.indexOf(k)>=0;};
    var L=[];function I(g,k,t,href,pg,btn,o){L.push(Object.assign({g:g,k:k,t:t,href:href,pg:pg,btn:btn},o||{}));}
    // Prof. Jazz na área da Assessoria individual: o menu só tem a assessoria; sai dela só por "Trocar de área"
    if(r.adm&&!ex&&(PG==='mentoria'||ss('bqufu-area')==='mentoria')){
      I('Assessoria','ment','Mentorados','/mentoria/#mentorados','mentoria','tabResp');
      I('Assessoria','dash','Dashboard dos alunos','/mentoria/#dashboards','mentoria','tabDashs');
      I('Assessoria','cadastro','Cadastro','/mentoria/#cadastro','mentoria','tabCad');
      I('Assessoria','mat','Materiais para todos','/mentoria/#gerais','mentoria','tabGerais');
      I('Assessoria','agenda','Atendimentos','/atendimentos/','atendimentos',null,{fora:true});
      I('Assessoria','ver','Ver como aluno','/mentoria/#exemplo','mentoria','tabExM');
      I('Assessoria','troca','Trocar de área','/?area=escolher','',null,{fora:true});
      I('Estudar','banco','Banco de Questões','/bancodequestoes/','bancodequestoes');
      I('Estudar','aulas','Minhas Aulas','/minhasaulas/','minhasaulas');
      I('Estudar','apoio','Salinha de Apoio','/apoio/','apoio');
      return {L:L,al:false,ex:false};}
    // Estudar
    I('Estudar','sala','Sala de Estudos','/estudos/#sala','estudos','tabSala');
    I('Estudar','apoio','Salinha de Apoio','/apoio/','apoio');
    if(al)I('Estudar','cad','Caderno de Erros','/estudos/#caderno','estudos','tabCad');
    if(al)I('Estudar','sim',ass?'Simulados':'Simulados PREPARA UFU','/estudos/#simulados','estudos','tabSim');
    I('Estudar','banco','Banco de Questões','/bancodequestoes/','bancodequestoes');
    I('Estudar','aulas','Minhas Aulas','/minhasaulas/','minhasaulas');
    if(mt)I('Estudar','mat','Materiais','/mentoria/#materiais','mentoria','tabMat',{volta:1});
    else I('Estudar','mat','Materiais','/aulas/#materiais','aulas','tabMat',{volta:1});
    // Organizar
    if(mt){I('Organizar','ini','Início','/mentoria/#inicio','mentoria','tabInicio');
      I('Organizar','crono','Cronograma Semanal','/mentoria/#cronograma','mentoria','tabCrono');
      I('Organizar','plano','Plano de Estudos','/mentoria/#plano','mentoria','tabPlano');
      I('Organizar','enc','Encontros','/mentoria/#encontros','mentoria','tabEnc');}
    else if(al){if(rec('crono'))I('Organizar','crono','Cronograma Semanal','/assessoria/#cronograma','assessoria','tabCrono');
      if(rec('plano'))I('Organizar','plano','Plano de Estudos','/assessoria/#plano','assessoria','tabPlano');}
    if(al)I('Organizar','agenda','Agenda','/aulas/#agenda','aulas','tabAg');
    if(mt){I('Organizar','perfil','Perfil de estudos','/mentoria/#perfil','mentoria','tabForm');I('Organizar','duv','Dúvidas','/mentoria/#duvidas','mentoria','tabFaq');}
    else if(al&&(ass||r.rec.length)){if(rec('crono'))I('Organizar','perfil','Perfil de estudos','/assessoria/#perfil','assessoria','tabForm');I('Organizar','duv','Dúvidas','/assessoria/#duvidas','assessoria','tabFaq');}
    if(al&&!ass&&!r.rec.length)I('Organizar','lock','Assessoria PREPARA UFU','/assessoria/','assessoria',null,{lock:true});
    // Acompanhar
    if(mt)I('Progresso','dash','Meu Dashboard','/mentoria/#dashboard','mentoria','tabDash');
    else if(al&&rec('dash'))I('Progresso','dash','Meu Dashboard','/estudos/#painel','estudos','tabPainel');
    if(al)I('Progresso','cad','Caderno de Erros','/estudos/#caderno','estudos','tabCad',{dup:true});
    if(al&&ass)I('Progresso','conq','Minhas Conquistas','/estudos/#conquistas','estudos','tabConq');
    // professor/assessora: os itens do aluno abrem no "Ver como aluno" (aluno exemplo)
    if(r.staff&&!ex){I('Progresso','dash','Meu Dashboard','/estudos/#painel','estudos',null,{exAl:1,fora:true});
      I('Progresso','cad','Caderno de Erros','/estudos/#caderno','estudos',null,{exAl:1,fora:true});
      I('Progresso','sim','Simulados','/estudos/#simulados','estudos',null,{exAl:1,fora:true});
      I('Progresso','conq','Minhas Conquistas','/estudos/#conquistas','estudos',null,{exAl:1,fora:true});}
    I('Progresso','rank','Ranking da turma','/estudos/#ranking','estudos','tabRank');
    // Equipe
    if(r.staff&&!ex){
      if(!al){I('Estudar','agenda','Agenda','/aulas/#agenda','aulas','tabAg');}
      I('Equipe','turma','Comportamento da turma','/assessoria/#turma','assessoria','tabGeral');
      I('Equipe','alunos','Alunos','/assessoria/#alunos','assessoria','tabResp');
      I('Equipe','dash','Dashboard dos alunos','/estudos/#alunos','estudos','tabAlunos');
      I('Equipe','sim','Simulados PREPARA UFU','/estudos/#spadmin','estudos','tabSpA');
      if(!al)I('Equipe','plano','Plano de Estudos da turma','/assessoria/#plano','assessoria','tabPlano');
      if(r.adm)I('Equipe','cadastro','Cadastro','/assessoria/#cadastro','assessoria','tabCad');
      I('Equipe','agenda','Atendimentos','/atendimentos/','atendimentos',null,{fora:true});
      I('Equipe','ver','Ver como aluno','/estudos/#ver','estudos','tabEx',{ver:true});
      if(r.adm)I('Equipe','den','Denúncias','/estudos/#denuncias','estudos','tabDen');
      if(r.adm)I('Equipe','ment','Assessoria individual','/mentoria/','mentoria',null,{fora:true});}
    return {L:L,al:al,ex:ex};}

  var CSS='\
 #mnSide a.it,#mnTop .dd a{position:relative}.mnEsp{margin-left:auto;min-width:20px;height:20px;padding:0 6px;border-radius:999px;background:#E5484D;color:#fff;font:800 11px/20px var(--body,system-ui);text-align:center;flex:none}body.mn-mini #mnSide .mnEsp{position:absolute;top:4px;right:8px;min-width:16px;height:16px;line-height:16px;font-size:10px;padding:0 4px}.mnEspG{display:inline-block;width:8px;height:8px;border-radius:50%;background:#E5484D;margin-left:4px;vertical-align:middle}\
body.mn{padding-left:248px}body.mn>header{margin-left:-248px}\
@media screen and (min-width:1001px){body.mn>main,body.mn>main.largo,body.mn>main.va,body.mn>main.ap{max-width:2400px;padding-left:clamp(16px,1.5vw,36px);padding-right:clamp(16px,1.5vw,36px)}body.mn .subnav .in{max-width:2400px}body.mn-topo .wrap{max-width:2600px;padding-left:clamp(18px,1.5vw,36px);padding-right:clamp(18px,1.5vw,36px)}}\
body.mn>header nav.tabs>a,.mn-esc{display:none!important}\
#mnSide{position:fixed;left:0;top:0;bottom:0;width:248px;z-index:40;background:var(--card,#132238);border-right:1px solid var(--line,#2a3a55);display:flex;flex-direction:column;font-family:var(--body,system-ui)}\
#mnSide .tb{display:grid;gap:3px;margin:12px 12px 8px;padding:3px;border-radius:12px;background:var(--soft,rgba(127,140,160,.15))}\
#mnSide .tb button{border:0;background:none;color:var(--muted,#8a97ad);font:700 12px var(--body,system-ui);padding:8px 2px;overflow:hidden;text-overflow:ellipsis;border-radius:9px;cursor:pointer;white-space:nowrap}\
#mnSide .tb button.on{background:var(--bg,#0b1424);color:var(--ink,#fff);box-shadow:0 1px 4px rgba(0,0,0,.18)}\
#mnSide .ls{flex:1;overflow:auto;padding:4px 10px 12px;display:flex;flex-direction:column;gap:2px}\
#mnSide a.it{display:flex;align-items:center;gap:11px;padding:10px 12px;border-radius:11px;color:var(--ink,#e8eef7);text-decoration:none;font:600 14.5px var(--body,system-ui);border:1px solid transparent}\
#mnSide a.it svg{width:20px;height:20px;flex:none;opacity:.75}\
#mnSide a.it:hover{background:var(--soft,rgba(127,140,160,.12))}\
#mnSide a.it.on{background:rgba(58,140,203,.16);border-color:rgba(58,140,203,.45);color:var(--ink,#fff)}#mnSide a.it.on svg{opacity:1;color:#3A8CCB}\
#mnSide a.it.lock{color:#C9A227}#mnSide a.it.lock svg{opacity:1}\
#mnSide .ex{margin:0 12px 12px;padding:9px 11px;border-radius:11px;background:rgba(242,200,17,.14);border:1px solid rgba(242,200,17,.5);font:600 12.5px var(--body,system-ui);color:var(--ink,#fff)}\
#mnSide .ex button{display:block;width:100%;margin-top:8px;border:0;border-radius:9px;padding:8px;background:#F2C811;color:#16304F;font:800 12.5px var(--body,system-ui);cursor:pointer}\
#mnSide .hd{display:none}\
#mnSide .gi{display:none}#mnSide .gi svg{width:19px;height:19px}\
#mnSide .mnMini{margin:8px 12px 12px;border:1px solid var(--line,#2a3a55);background:none;color:var(--muted,#8a97ad);border-radius:10px;padding:8px;font:700 12.5px var(--body,system-ui);cursor:pointer}#mnSide .mnMini:hover{color:var(--ink,#fff)}\
@media (min-width:1001px){body.mn.mn-mini{padding-left:72px}body.mn.mn-mini>header{margin-left:-72px}body.mn-mini #mnSide{width:72px}\
 body.mn-mini #mnSide .tb{grid-template-columns:1fr!important;margin:10px 8px}body.mn-mini #mnSide .gt{display:none}body.mn-mini #mnSide .gi{display:inline-flex}body.mn-mini #mnSide .tb button{padding:8px 0}\
 body.mn-mini #mnSide .ls{padding:4px 8px}body.mn-mini #mnSide a.it{justify-content:center;padding:11px 0}body.mn-mini #mnSide a.it span{display:none}body.mn-mini #mnSide a.it svg{width:22px;height:22px}\
 body.mn-mini #mnSide .ex{margin:8px;padding:6px;font-size:0}body.mn-mini #mnSide .ex button{margin:0;font-size:18px;padding:8px 0;line-height:1}body.mn-mini #mnSide .ex .st{display:none}body.mn-mini #mnSide .mnMini{margin:8px;font-size:16px}}\
@media (max-width:1000px){#mnSide .mnMini{display:none}}\
#mnTop{display:none}\
@media (min-width:1001px){body.mn-topo{padding-left:0!important}body.mn-topo>header{margin-left:0!important;position:relative;z-index:65}body.mn-topo #mnSide{display:none}\
 body.mn-topo #mnTop{display:flex;flex-basis:100%;align-items:center;gap:8px;flex-wrap:wrap;padding-top:10px;margin-top:2px;border-top:1px solid rgba(255,255,255,.12)}\
 #mnTop .gr{position:relative}#mnTop .gb{display:inline-flex;align-items:center;gap:8px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.06);color:#fff;border-radius:999px;padding:8px 16px;font:700 14px var(--body,system-ui);cursor:pointer}\
 #mnTop .gb svg{width:18px;height:18px}#mnTop .gb.on{background:#3A8CCB;border-color:#3A8CCB}#mnTop .gb i{font-style:normal;opacity:.7;font-size:11px}\
 #mnTop .dd{position:absolute;left:0;top:calc(100% + 8px);z-index:70;min-width:260px;background:var(--card,#151C2E);border:1px solid var(--line,#262E46);border-radius:14px;box-shadow:0 18px 40px rgba(0,0,0,.35);padding:6px;display:none}\
 #mnTop .gr.ab .dd{display:block}#mnTop .dd a{display:flex;align-items:center;gap:11px;padding:10px 12px;border-radius:10px;color:var(--ink,#eef0f7);text-decoration:none;font:600 14.5px var(--body,system-ui)}\
 #mnTop .dd a svg{width:19px;height:19px;opacity:.8}#mnTop .dd a:hover{background:var(--soft,rgba(127,140,160,.12))}#mnTop .dd a.on{background:rgba(58,140,203,.16);color:var(--ink,#fff)}\
 #mnTop .vx{margin-left:auto;border:0;border-radius:999px;padding:8px 16px;background:#F2C811;color:#16304F;font:800 13.5px var(--body,system-ui);cursor:pointer}}\
#mnBtn{display:none;width:40px;height:40px;border-radius:12px;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);color:#fff;font-size:20px;cursor:pointer;flex:none}\
#mnVeu{display:none}\
@media (max-width:1000px){body.mn{padding-left:0}body.mn>header{margin-left:0}\
 #mnBtn{display:inline-flex;align-items:center;justify-content:center}\
 #mnSide{top:0!important;transform:translateX(-105%);transition:transform .2s;width:280px;box-shadow:0 0 40px rgba(0,0,0,.45);z-index:90}\
 #mnSide .hd{display:flex;align-items:center;justify-content:space-between;padding:14px 14px 0;font:800 16px var(--display,system-ui);color:var(--ink,#fff)}\
 #mnSide .hd button{border:0;background:none;color:var(--muted,#999);font-size:22px;cursor:pointer}\
 body.mn-aberto #mnSide{transform:none}\
 body.mn-aberto #mnVeu{display:block;position:fixed;inset:0;z-index:89;background:rgba(5,8,18,.55)}}\
@media print{#mnSide,#mnBtn{display:none!important}body.mn{padding-left:0}body.mn>header{margin-left:0}}';

  var R=null,M=null,GRP=null,GRPU=false;
  function el(id){return document.getElementById(id);}
  function ativo(it){if(it.exAl||it.pg!==PG)return false;if(it.fora||!it.btn)return true;var b=el(it.btn);return !!(b&&!it.ver&&b.classList.contains('on'));}
  var COM_ALUNO=['estudos','assessoria','aulas','apoio','bancodequestoes','minhasaulas']; /* páginas que têm versão do aluno */
  function vaiPara(it,ev){
    if(it.ver&&PG!=='estudos'){ev&&ev.preventDefault();ss('bqufu-exemplo','assessoria');
      if(COM_ALUNO.indexOf(PG)>=0){if(PG==='assessoria'&&/^#(turma|alunos|cadastro)$/.test(location.hash))history.replaceState(null,'',location.pathname);location.reload();}
      else location.href='/estudos/#sala';return;}
    if(it.exAl){ev&&ev.preventDefault();ss('bqufu-exemplo','assessoria');var pa=it.href.split('#');
      if(location.pathname===pa[0]){location.hash=pa[1]||'';location.reload();}else location.href=it.href;return;}
    if(it.pg===PG&&it.btn&&el(it.btn)){ev&&ev.preventDefault();var b=el(it.btn);
      if(it.ver||it.volta||!b.classList.contains('on'))b.click();
      if(!it.ver)try{history.replaceState(null,'',it.href.replace(/^[^#]*/,'')||location.pathname);}catch(e){}
      document.body.classList.remove('mn-aberto');setTimeout(marca,60);return;}
    document.body.classList.remove('mn-aberto');}
  /* Balãozinho da Salinha de Apoio: mensagens que ESTA pessoa ainda não leu (como no WhatsApp; apoio_nao_lidas; as próprias
     não contam). Some quando ela abre a Salinha (a página chama apoio_li e window.mnEspera). Atualiza a cada 60 s.
     Ver _dev/sql/apoio_lidas.sql. */
  var NESP=0;function bEsp(x){return x.k==='apoio'&&NESP>0&&!x.lock?'<b class="mnEsp" title="'+NESP+' mensage'+(NESP>1?'ns novas':'m nova')+' na Salinha de Apoio">'+NESP+'</b>':'';}
  function gEsp(g){return NESP>0&&M.L.some(function(x){return x.g===g&&x.k==='apoio'&&!x.lock;})?'<span class="mnEspG" aria-hidden="true"></span>':'';}
  function espera(){if(typeof SB==='undefined'||!SB||!SB.rpc||document.hidden)return;SB.rpc('apoio_nao_lidas').then(function(r){var n=r&&!r.error?(r.data|0):0;if(n!==NESP){NESP=n;try{desenha();}catch(e){}}},function(){});}
  window.mnEspera=espera;
  function desenha(){var s=el('mnSide');var gs=[];M.L.forEach(function(x){if(gs.indexOf(x.g)<0)gs.push(x.g);});
    if(!GRP||gs.indexOf(GRP)<0){var a=M.L.filter(function(x){return !x.dup&&ativo(x);})[0];GRP=a?a.g:gs[0];}
    s.innerHTML='<div class="hd"><span>Menu</span><button type="button" aria-label="Fechar menu">✕</button></div>'+
      (M.ex?'<div class="ex">Você está vendo a plataforma como aluno: o menu Equipe some, como para ele.<button type="button" id="mnSaiEx" title="Voltar à visão do professor"><span class="sa">←</span><span class="st"> Voltar à visão do professor</span></button></div>':'')+
      (gs.length>1?'<div class="tb" style="grid-template-columns:repeat('+(gs.length>3?2:gs.length)+',minmax(0,1fr))">'+gs.map(function(g){return '<button type="button" data-g="'+g+'" title="'+g+'"'+(g===GRP?' class="on"':'')+'><span class="gi">'+svg(GI[g])+'</span><span class="gt">'+g+(g!==GRP?gEsp(g):'')+'</span></button>';}).join('')+'</div>':'<div style="height:10px"></div>')+
      '<nav class="ls" aria-label="Menu da plataforma">'+M.L.filter(function(x){return x.g===GRP;}).map(function(x,i){return '<a class="it'+(x.lock?' lock':'')+'" href="'+x.href+'" title="'+x.t+'" data-i="'+M.L.indexOf(x)+'">'+svg(x.lock?'lock':x.k)+'<span>'+x.t+'</span>'+bEsp(x)+'</a>';}).join('')+'</nav><button type="button" class="mnMini" id="mnMini" title="'+(mini()?'Abrir o menu':'Recolher o menu')+'">'+(mini()?'»':'« Recolher menu')+'</button>';
    s.querySelectorAll('.tb button').forEach(function(b){b.onclick=function(){GRP=b.dataset.g;GRPU=true;desenha();};});
    s.querySelectorAll('a.it').forEach(function(a){a.onclick=function(ev){vaiPara(M.L[+a.dataset.i],ev);};});
    var mb=el('mnMini');if(mb)mb.onclick=function(){try{localStorage.setItem('bqufu-menu-mini-'+PG,mini()?'0':'1');}catch(e){}document.body.classList.toggle('mn-mini',mini());desenha();};
    var sx=el('mnSaiEx');if(sx)sx.onclick=function(){ss('bqufu-exemplo',null);ss('bqufu-ver',null);ss('bqufu-va-aluno',null);if(COM_ALUNO.indexOf(PG)>=0)location.reload();else location.href='/estudos/#alunos';};
    var f=s.querySelector('.hd button');if(f)f.onclick=function(){document.body.classList.remove('mn-aberto');};
    desenhaTopo();marca();salvaPre();}
  var EMAILPRE='';
  function salvaPre(){try{if(!EMAILPRE||!M)return;var c=JSON.parse(localStorage.getItem('bqufu-mnpre')||'null');if(!c||c.email!==EMAILPRE)c={email:EMAILPRE,lados:{},topos:{}};
    c.css=CSS;c.v=MYV;var s=el('mnSide'),t=el('mnTop');if(TOPO){if(t)c.topos[PG]=t.outerHTML;}else if(s){c.lados[PG]=s.outerHTML;c.lado=s.outerHTML;}
    localStorage.setItem('bqufu-mnpre',JSON.stringify(c));}catch(e){}}
  function desenhaTopo(){var t=el('mnTop');if(!t)return;var gs=[];M.L.forEach(function(x){if(gs.indexOf(x.g)<0)gs.push(x.g);});
    t.innerHTML=gs.map(function(g){var its=M.L.filter(function(x){return x.g===g;});var on=its.some(function(x){return !x.dup&&ativo(x);});
      return '<div class="gr"><button type="button" class="gb'+(on?' on':'')+'" data-g="'+g+'">'+svg(GI[g])+g+gEsp(g)+' <i>▾</i></button><div class="dd">'+its.map(function(x){return '<a href="'+x.href+'" data-i="'+M.L.indexOf(x)+'"'+(ativo(x)?' class="on"':'')+'>'+svg(x.lock?'lock':x.k)+'<span>'+x.t+'</span>'+bEsp(x)+'</a>';}).join('')+'</div></div>';}).join('')+
      (M.ex?'<button type="button" class="vx" id="mnSaiEx2">← Voltar à visão do professor</button>':'');
    t.querySelectorAll('.gb').forEach(function(b){b.onclick=function(ev){ev.stopPropagation();var gr=b.parentNode,ab=gr.classList.contains('ab');t.querySelectorAll('.gr').forEach(function(x){x.classList.remove('ab');});if(!ab)gr.classList.add('ab');};});
    t.querySelectorAll('.dd a').forEach(function(a){a.onclick=function(ev){t.querySelectorAll('.gr').forEach(function(x){x.classList.remove('ab');});vaiPara(M.L[+a.dataset.i],ev);};});
    var v=el('mnSaiEx2');if(v)v.onclick=function(){ss('bqufu-exemplo',null);ss('bqufu-ver',null);ss('bqufu-va-aluno',null);if(COM_ALUNO.indexOf(PG)>=0)location.reload();else location.href='/estudos/#alunos';};}
  document.addEventListener('click',function(){var t=el('mnTop');if(t)t.querySelectorAll('.gr.ab').forEach(function(x){x.classList.remove('ab');});});
  function marca(){var s=el('mnSide');if(!s)return;
    if(!GRPU&&M){var at=M.L.filter(function(x){return !x.dup&&ativo(x);})[0];if(at&&at.g!==GRP){GRP=at.g;desenha();return;}}
   s.querySelectorAll('a.it').forEach(function(a){a.classList.toggle('on',ativo(M.L[+a.dataset.i]));});
    // esconde no topo as abas desta página que já estão na lateral
    M.L.forEach(function(x){if(x.pg===PG&&x.btn){var b=el(x.btn);if(b)b.classList.add('mn-esc');}});
    document.querySelectorAll('nav.subnav').forEach(function(n){n.style.display='';var vs=[].some.call(n.querySelectorAll('button,a,span'),function(b){return !b.hidden&&!b.classList.contains('mn-esc')&&b.offsetParent!==null&&b.textContent.trim();});n.style.display=vs?'':'none';});}
  function posiciona(){var s=el('mnSide'),h=document.querySelector('body>header');if(!s||!h||innerWidth<=1000)return;s.style.top=Math.max(0,h.getBoundingClientRect().bottom)+'px';}
  function abreHash(){if(!location.hash)return;var h=location.hash;
    var it=M.L.filter(function(x){return x.pg===PG&&x.btn&&x.href.indexOf(h)>=0&&x.href.slice(x.href.indexOf('#'))===h;})[0];if(!it)return;
    var n=0,t=setInterval(function(){var b=el(it.btn);n++;if(b&&(!b.hidden||it.ver)&&(n>3||!it.ver)){clearInterval(t);if(it.ver){if(!ss('bqufu-exemplo'))b.click();}else if(!b.classList.contains('on'))b.click();setTimeout(marca,60);}else if(n>40)clearInterval(t);},150);}
  async function inicia(){
    if(typeof SB==='undefined'||!SB||!document.querySelector('body>header'))return;
    var r0=await SB.auth.getSession();var se=r0&&r0.data&&r0.data.session;if(!se)return;
    var email=(se.user.email||'').toLowerCase();EMAILPRE=email;R=await papel(email);if(PG==='mentoria'&&R.adm)ss('bqufu-area','mentoria');M=itens(R);
    if(!el('mnCss')){var st=document.createElement('style');st.id='mnCss';st.textContent=CSS;document.head.appendChild(st);}
    var s=el('mnSide');if(!s){s=document.createElement('aside');s.id='mnSide';document.body.appendChild(s);}
    var v=document.createElement('div');v.id='mnVeu';v.onclick=function(){document.body.classList.remove('mn-aberto');};document.body.appendChild(v);
    var hd=document.querySelector('body>header');var bt0=el('mnBtn');if(bt0)bt0.remove();var bt=document.createElement('button');bt.id='mnBtn';bt.type='button';bt.setAttribute('aria-label','Abrir menu');bt.textContent='☰';
    bt.onclick=function(){document.body.classList.add('mn-aberto');};hd.insertBefore(bt,hd.firstChild);
    if(TOPO){var tp=el('mnTop');if(!tp){tp=document.createElement('nav');tp.id='mnTop';tp.setAttribute('aria-label','Menu da plataforma');hd.appendChild(tp);}document.body.classList.add('mn-topo');}
    document.body.classList.add('mn');document.body.classList.toggle('mn-mini',mini());desenha();posiciona();abreHash();
    addEventListener('hashchange',function(){abreHash();setTimeout(function(){GRP=null;GRPU=false;desenha();},500);});
    addEventListener('scroll',posiciona,{passive:true});addEventListener('resize',posiciona);
    setInterval(function(){marca();posiciona();},700);espera();setInterval(espera,60000);document.addEventListener('visibilitychange',function(){if(!document.hidden)espera();});
    try{var gs=document.createElement('script');gs.src='/js/gamificacao.js?v='+MYV;gs.onload=function(){if(window.Gami)window.Gami.inicia({email:email,staff:!!R.staff});};document.head.appendChild(gs);}catch(e){}
    window.menuPlataforma={redesenha:function(){ss('bqufu-menu-'+email,null);papel(email).then(function(r){R=r;M=itens(r);GRP=null;desenha();});}};}
  // o "Ver como aluno" muda o menu: observa o sessionStorage
  var exAnt=ss('bqufu-exemplo');setInterval(function(){var e=ss('bqufu-exemplo');if(e!==exAnt&&R){exAnt=e;M=itens(R);GRP=null;desenha();}},800);
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(inicia,50);});else setTimeout(inicia,50);
})();
