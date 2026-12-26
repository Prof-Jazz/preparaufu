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
    'Inglês':'do Inglês','Espanhol':'do Espanhol','Francês':'do Francês','Artes':'de Artes','Educação Física':'da Educação Física'};
  var UNID={chama:['dia','dias'],ampulheta:['h','h'],escalada:['questão','questões'],fenix:['virada','viradas'],campus:['semana','semanas'],diad:['ponto','pontos'],aulas:['aula','aulas']};
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function img(id,g){return '/img/trofeus/'+(g?'512':'256')+'/'+id+'.webp';}
  function dataBR(t){var d=new Date(t);return String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0')+'/'+d.getFullYear();}
  function ss(k){try{return sessionStorage.getItem(k);}catch(e){return null;}}
  function nomeTrofeu(t){if(t.cat==='brasoes'&&t.por_disc&&t.disc)return t.nome+' '+(ART[t.disc]||('de '+t.disc));
    if(t.id==='campus-mapa'&&t.disc)return 'Mapa de '+(t.disc==='Português'?'Língua Portuguesa':t.disc);return t.nome;}
  /* quem está sendo visto: o próprio aluno, o aluno do "Ver como aluno" ou o aluno aberto pelo admin */
  function alvo(){var ex=ss('bqufu-exemplo');if(ex){try{var v=JSON.parse(ss('bqufu-ver')||'null');if(v&&v.email)return {email:v.email,nome:v.nome||'',ver:true};}catch(e){}return {email:EXEMPLO,nome:'Aluno exemplo',ver:true};}
    if(ss('bqufu-mentoria-puro')){try{var m=JSON.parse(ss('bqufu-mentoria-ver')||'null');if(m&&m.email)return {email:m.email,nome:m.nome||'',ver:true};}catch(e){}}
    return null;}


  /* ===================== AVATARES ===================== */
  /* 75 avatares: profissões (11–25) em versão feminina e masculina */
  var AV1=[['coruja','Coruja'],['raposa','Raposa'],['panda','Panda'],['gato','Gato'],['cachorro','Cachorro'],['coelho','Coelho'],['urso','Urso'],['pinguim','Pinguim'],['lontra','Lontra'],['hamster','Hamster']];
  var AVP=[['medicina','Médica','Médico'],['direito','Advogada','Advogado'],['engenharia','Engenheira','Engenheiro'],['odontologia','Dentista','Dentista'],['psicologia','Psicóloga','Psicólogo'],['arquitetura','Arquiteta','Arquiteto'],['veterinaria','Veterinária','Veterinário'],['computacao','Programadora','Programador'],['agronomia','Agrônoma','Agrônomo'],['enfermagem','Enfermeira','Enfermeiro'],['fisioterapia','Fisioterapeuta','Fisioterapeuta'],['educacao-fisica','Ed. Física','Ed. Física'],['jornalismo','Jornalista','Jornalista'],['biologia','Bióloga','Biólogo'],['quimica','Química','Químico']];
  var AV2=[['capivara','Capivara'],['lobo-guara','Lobo-guará'],['onca','Onça'],['tucano','Tucano'],['arara','Arara'],['tamandua','Tamanduá'],['preguica','Preguiça'],['mico','Mico'],['boto','Boto'],['tatu','Tatu'],['dragao','Dragão'],['unicornio','Unicórnio'],['fenix','Fênix'],['grifo','Grifo'],['kitsune','Kitsune'],['yeti','Yeti'],['kraken','Kraken'],['pegaso','Pégaso'],['golem','Golem'],['espirito','Espírito'],['astronauta','Astronauta'],['robo','Robô'],['alien','Alien'],['cientista','Cientista'],['planeta','Planeta'],['gamer','Gamer'],['musico','Músico'],['skatista','Skatista'],['futebol','Futebol'],['volei','Vôlei'],['leitor','Leitor'],['artista','Artista'],['cozinheiro','Cozinheiro'],['fotografo','Fotógrafo'],['corredor','Corredor']];
  var AVLIST=[];var pad=function(n){return String(n).padStart(2,'0');};
  AV1.forEach(function(x,i){AVLIST.push({id:'avatar-'+pad(i+1)+'-'+x[0],nome:x[1],n:i+1});});
  AVP.forEach(function(x,i){var n=11+i;AVLIST.push({id:'avatar-'+pad(n)+'-'+x[0]+'-feminino',nome:x[1],n:n});AVLIST.push({id:'avatar-'+pad(n)+'-'+x[0]+'-masculino',nome:x[2],n:n});});
  AV2.forEach(function(x,i){AVLIST.push({id:'avatar-'+pad(26+i)+'-'+x[0],nome:x[1],n:26+i});});
  var AVG=[['Animais estudiosos',1,10],['Futuras profissões',11,25],['Fauna brasileira',26,35],['Criaturas fantásticas',36,45],['Espaço e ciência',46,50],['Estilos e hobbies',51,60]];
  var ADMIN='jesrrael.santos@gmail.com';
  function avUrl(id,g){return '/img/avatares/'+(g?'256':'96')+'/'+id+'.webp';}
  function iniciais(n){var p=String(n||'').trim().split(/\s+/).filter(Boolean);return ((p[0]||'?')[0]+(p.length>1?p[p.length-1][0]:'')).toUpperCase();}
  /* círculo do avatar (ou iniciais em círculo neutro quando ainda não escolheu) */
  function avHtml(av,nome,px){css();px=px||32;var st='width:'+px+'px;height:'+px+'px;';
    return av?'<img class="gm-av" src="'+avUrl(av,px>96)+'" alt="" style="'+st+'">':'<span class="gm-av ini" style="'+st+'font-size:'+Math.round(px*0.38)+'px">'+esc(iniciais(nome))+'</span>';}
  var _mapa=null;
  function avMapa(){if(!_mapa)_mapa=SB.rpc('avatares_lista').then(function(r){var m={};(r.data||[]).forEach(function(x){m[String(x.email).toLowerCase()]=x.avatar;});return m;}).catch(function(){return {};});return _mapa;}
  function avUids(uids){if(!uids||!uids.length)return Promise.resolve({});return SB.rpc('avatares_uid',{p_uids:uids}).then(function(r){var m={};(r.data||[]).forEach(function(x){m[x.uid]=x.avatar;});return m;}).catch(function(){return {};});}
  var CSSAV='\
.gm-av{display:inline-block;border-radius:50%;object-fit:cover;flex:none;vertical-align:middle;background:#e8edf5}\
.gm-av.ini{display:inline-grid;place-items:center;background:linear-gradient(135deg,#94a3b8,#64748b);color:#fff;font-weight:800;font-family:var(--body,system-ui)}\
.gm-pick{position:fixed;inset:0;z-index:120;background:rgba(5,10,20,.72);display:flex;align-items:flex-start;justify-content:center;overflow:auto;padding:24px 12px}\
.gm-pick .bx{width:min(980px,100%);border-radius:24px;background:var(--card,#151C2E);color:var(--ink,#EEF0F7);border:1px solid var(--line,#262E46);padding:22px 22px 0;box-shadow:0 20px 60px rgba(0,0,0,.4)}\
.gm-pick h2{margin:0 0 4px;font:900 26px var(--display,inherit)}.gm-pick .sub{margin:0 0 14px;color:var(--muted,#9AA1BD);font-size:14px}\
.gm-pick h4{margin:18px 0 10px;font:800 15px var(--display,inherit)}\
.gm-pick .gr{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}\
.gm-pick .op{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px 6px;border-radius:16px;border:2px solid transparent;background:var(--soft,rgba(127,127,127,.1));cursor:pointer;font:inherit;color:inherit}\
.gm-pick .op img{width:84px;height:84px;border-radius:50%}.gm-pick .op span{font-size:12.5px;font-weight:700;text-align:center;line-height:1.2;min-height:2.4em;display:flex;align-items:center}\
.gm-pick .op:hover{border-color:rgba(58,140,203,.5)}.gm-pick .op.on{border-color:#3A8CCB;background:rgba(58,140,203,.18);box-shadow:0 0 0 3px rgba(58,140,203,.25)}\
.gm-pick .rod{position:sticky;bottom:0;display:flex;align-items:center;gap:12px;justify-content:flex-end;padding:14px 0 18px;margin-top:14px;background:linear-gradient(180deg,transparent,var(--card,#151C2E) 30%)}\
.gm-pick .rod .esc{display:flex;align-items:center;gap:10px;margin-right:auto;font-weight:700}.gm-pick .rod img{width:44px;height:44px;border-radius:50%}\
.gm-pick button.ok{border:0;border-radius:12px;padding:12px 22px;background:#3A8CCB;color:#fff;font:800 15px var(--body,system-ui);cursor:pointer}.gm-pick button.ok:disabled{opacity:.45;cursor:default}\
.gm-pick button.cc{border:1px solid var(--line,#262E46);border-radius:12px;padding:11px 16px;background:none;color:inherit;font:700 14px var(--body,system-ui);cursor:pointer}\
@media(max-width:760px){.gm-pick .gr{gap:6px}.gm-pick .bx{padding:16px 12px 0}.gm-pick .op{padding:8px 2px;border-radius:12px}.gm-pick .op img{width:54px;height:54px}.gm-pick .op span{font-size:10.5px}.gm-pick h2{font-size:22px}}';
  /* tela "Escolha seu avatar". obrig = não dá para fechar. email = de quem (admin no Ver como aluno) */
  function escolher(op){op=op||{};css();return new Promise(function(res){var sel=op.atual||null;
    var d=document.createElement('div');d.className='gm-pick';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');
    d.innerHTML='<div class="bx"><h2>'+(op.obrig?'Escolha seu avatar':'Trocar avatar')+'</h2><p class="sub">'+(op.ver?'Você está escolhendo para '+esc(op.nome||'o aluno')+'. ':'')+'Ele aparece ao lado do seu nome na plataforma: no cabeçalho, no Estudando agora, nas mensagens e no fórum das aulas. Você pode trocar quando quiser clicando nele.</p>'+
      (op.prof?'<h4>Exclusivo do professor</h4><div class="gr"><button type="button" class="op'+(sel==='avatar-professor-jazz'?' on':'')+'" data-av="avatar-professor-jazz"><img src="'+avUrl('avatar-professor-jazz',1)+'" alt=""><span>Prof. Jazz</span></button></div>':'')+
      AVG.map(function(g){return '<h4>'+g[0]+'</h4><div class="gr">'+AVLIST.filter(function(a){return a.n>=g[1]&&a.n<=g[2];}).map(function(a){return '<button type="button" class="op'+(a.id===sel?' on':'')+'" data-av="'+a.id+'"><img src="'+avUrl(a.id,1)+'" alt=""><span>'+esc(a.nome)+'</span></button>';}).join('')+'</div>';}).join('')+
      '<div class="rod"><span class="esc" id="gmPEsc"></span>'+(op.obrig?'':'<button type="button" class="cc">Cancelar</button>')+'<button type="button" class="ok"'+(sel?'':' disabled')+'>Confirmar</button></div><p class="pend" id="gmPMsg" style="color:#e11d48;margin:0 0 12px"></p></div>';
    function mostra(){var a=(sel==='avatar-professor-jazz'?[{id:sel,nome:'Prof. Jazz'}]:[]).concat(AVLIST).filter(function(x){return x.id===sel;})[0];d.querySelector('#gmPEsc').innerHTML=a?'<img src="'+avUrl(a.id)+'" alt="">'+esc(a.nome):'Toque num avatar para escolher';d.querySelector('.ok').disabled=!a;}
    d.querySelectorAll('.op').forEach(function(b){b.onclick=function(){sel=b.dataset.av;d.querySelectorAll('.op').forEach(function(x){x.classList.toggle('on',x===b);});mostra();};});
    var cc=d.querySelector('.cc');if(cc)cc.onclick=function(){d.remove();document.documentElement.style.overflow='';res(null);};
    d.querySelector('.ok').onclick=async function(){var b=this;b.disabled=true;var em=op.email;
      if(!em){var s=await SB.auth.getSession();em=s&&s.data&&s.data.session&&(s.data.session.user.email||'').toLowerCase();}
      var r=await SB.from('avatares').upsert({email:em,avatar:sel,atualizado:new Date().toISOString()});
      if(r.error){d.querySelector('#gmPMsg').textContent='Não foi possível salvar: '+(/row-level|policy/i.test(r.error.message)?'só o próprio aluno (ou o Prof. Jazz) pode trocar este avatar.':r.error.message);b.disabled=false;return;}
      _mapa=null;d.remove();document.documentElement.style.overflow='';res(sel);};
    mostra();document.body.appendChild(d);document.documentElement.style.overflow='hidden';});}
  /* obrigatório: aluno ou assessor sem avatar escolhe antes de continuar (o do professor é fixo) */
  var _exige=null;
  function exigeAvatar(){if(_exige)return _exige;_exige=(async function(){try{var s=await SB.auth.getSession();var em=s&&s.data&&s.data.session&&(s.data.session.user.email||'').toLowerCase();if(!em||em===ADMIN)return;
      var r=await SB.rpc('meu_avatar');if(r.error||r.data)return;await escolher({obrig:true});}catch(e){}})();return _exige;}
  var CSS='\
.gm-hd{display:inline-flex;align-items:center;gap:10px;flex:none;max-width:60vw}\
.gm-hd button{border:0;background:none;color:#fff;cursor:pointer;font:700 14px var(--body,system-ui);padding:0;display:inline-flex;align-items:center}\
.gm-eu{gap:8px;border-radius:999px;padding:2px 10px 2px 2px!important}.gm-eu:hover{background:rgba(255,255,255,.1)}.gm-eu .gm-av{box-shadow:0 0 0 2px rgba(255,255,255,.85)}\
.gm-eu .nm{max-width:130px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\
.gm-hd .sep{width:1px;height:26px;background:rgba(255,255,255,.3)}\
.gm-tr{gap:0;padding:4px 10px 4px 8px!important;border-radius:999px;background:rgba(255,255,255,.1)!important;border:1px solid rgba(255,255,255,.18)!important}.gm-tr:hover{background:rgba(255,255,255,.18)!important}\
.gm-tr img{width:24px;height:24px;margin-left:-5px;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))}.gm-tr img.t0{margin-left:0}.gm-tr .mais{font-size:12px;font-weight:800;margin-left:5px}.gm-tr .m1{display:none}\
@media(max-width:700px){.gm-hd{gap:6px}.gm-eu .nm{max-width:72px;font-size:13px}.gm-eu .gm-av{width:32px!important;height:32px!important}.gm-tr img.t1,.gm-tr img.t2,.gm-tr .m3{display:none}.gm-tr .m1{display:inline}.gm-hd .sep{height:20px}}\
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
  function css(){if(document.getElementById('gmCss'))return;var s=document.createElement('style');s.id='gmCss';s.textContent=CSS+CSSAV;document.head.appendChild(s);}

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
    if(!(await liberado(op.email||null))){el.innerHTML='<div class="gm-card" style="padding:22px"><h2 style="margin:0 0 6px">Minhas Conquistas</h2><p style="margin:0">As Conquistas fazem parte da Assessoria PREPARA UFU. Fale com o Prof. Jazz para saber mais.</p></div>';return;}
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
      var W=Math.max(760,Math.min(1300,Math.round((el.clientWidth||0)/1.3))),H=280,L=44,Rm=16,T=18,B=40,n=P.length,iw=W-L-Rm,ih=H-T-B;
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

  /* cabeçalho: [avatar + nome] | [cápsula de troféus: 3 mais altos + "+N"] — no celular, 1 troféu + contador */
  var CHIPK=null;function chaveVer(){return ss('bqufu-exemplo')+'|'+ss('bqufu-ver')+'|'+ss('bqufu-mentoria-puro')+'|'+ss('bqufu-mentoria-ver');}
  /* Conquistas só para Assessoria completa / assessoria individual / aluno exemplo (avatar é para todos) */
  var _lib={};function liberado(email){var k=email?String(email).toLowerCase():'eu';if(!_lib[k])_lib[k]=SB.rpc('conquistas_liberadas',email?{p_email:email}:{}).then(function(r){return !r.error&&!!r.data;},function(){return false;});return _lib[k];}
  async function chip(ctx){var hd=document.querySelector('body>header');if(!hd)return;CHIPK=chaveVer();
    var a=alvo(),email=a?a.email:ctx.email,nome=a?a.nome:'',eu=!a;
    var rq=[SB.rpc('meu_avatar',a?{p_email:email}:{})];if((!ctx.staff||a)&&await liberado(a?email:null))rq.push(SB.rpc('trofeus_conquistados',a?{p_email:email}:{}));
    var rr=await Promise.all(rq);var av=rr[0]&&rr[0].data||null,L=rr[1]&&!rr[1].error?(rr[1].data||[]).slice():null;
    if(!nome){try{var n=await SB.rpc('meu_nome');nome=(n&&n.data)||'';}catch(e){}}
    if(!nome&&ctx.email===ADMIN)nome='Prof. Jazz';
    var prim=String(nome||'').trim().split(/\s+/)[0]||'Você';
    var old=document.getElementById('gmChip');if(old)old.remove();
    var c=document.createElement('div');c.id='gmChip';c.className='gm-hd';
    var h='<button type="button" class="gm-eu" title="'+'Trocar avatar'+'">'+avHtml(av,nome,38)+'<span class="nm">'+esc(prim)+'</span></button>';
    if(L){L.sort(function(x,y){return y.nivel-x.nivel||new Date(y.em)-new Date(x.em);});
      h+='<span class="sep" aria-hidden="true"></span><button type="button" class="gm-tr" title="Minhas Conquistas">'+(L.length?L.slice(0,3).map(function(t,i){return '<img class="t'+i+'" src="'+img(t.id)+'" alt="">';}).join('')+(L.length>1?'<span class="mais m1">+'+(L.length-1)+'</span>':'')+(L.length>3?'<span class="mais m3">+'+(L.length-3)+'</span>':''):'<span class="mais">0 troféus</span>')+'</button>';}
    c.innerHTML=h;
    var ir=function(){if(location.pathname.indexOf('/estudos/')===0)location.hash='#conquistas';else location.href='/estudos/#conquistas';};
    var tr=c.querySelector('.gm-tr');if(tr)tr.onclick=ir;
    c.querySelector('.gm-eu').onclick=async function(){var x=await escolher({atual:av,email:a?email:null,ver:!!a,nome:nome,prof:ctx.email===ADMIN&&eu});if(x)chip(ctx);};
    var nav=hd.querySelector('nav.tabs');if(nav)nav.insertBefore(c,nav.firstChild);else hd.appendChild(c);
    return L;}
  /* avisos: um resumo na 1ª vez (troféus retroativos ou vários de uma vez) ou "Nova conquista: X" */
  var mostrados={};
  function caixa(){var b=document.getElementById('gmToasts');if(!b){b=document.createElement('div');b.id='gmToasts';b.className='gm-toasts';document.body.appendChild(b);}return b;}
  function toast(icone,tit,sub){var b=caixa(),t=document.createElement('div');t.className='gm-toast';t.setAttribute('role','status');
    t.innerHTML='<img src="'+img(icone)+'" alt=""><div><b>'+esc(tit)+'</b><small>'+sub+'</small></div><button class="x" aria-label="Fechar">×</button>';
    t.querySelector('.x').onclick=function(){t.remove();};b.appendChild(t);setTimeout(function(){t.remove();},12000);}
  async function avisos(ctx){if(ctx.staff||alvo())return;if(!(await liberado(null)))return;
    var r=await SB.rpc('trofeus_conquistados');if(r.error)return;var L=r.data||[];
    var novos=L.filter(function(t){return !t.visto&&!mostrados[t.id+'|'+t.disc];});if(!novos.length)return;
    novos.forEach(function(t){mostrados[t.id+'|'+t.disc]=1;});
    if(novos.some(function(t){return t.retro;})||novos.length>3){var top=L.slice().sort(function(a,b){return b.nivel-a.nivel;})[0];
      toast(top.id,'Você já conquistou '+L.length+(L.length===1?' troféu!':' troféus!'),'<a href="/estudos/#conquistas">Ver minhas conquistas</a>');}
    else novos.forEach(function(t){toast(t.id,'Nova conquista: '+nomeTrofeu({id:t.id,cat:t.cat,nome:t.nome,disc:t.disc,por_disc:!!t.disc}),'<a href="/estudos/#conquistas">Ver minhas conquistas</a>');});
    await SB.rpc('trofeus_vistos');if(novos.length)chip(ctx);}

  async function inicia(ctx){css();if(!alvo())await exigeAvatar();try{await chip(ctx);}catch(e){}
    if(!ctx.staff){setTimeout(function(){avisos(ctx).catch(function(){});},2500);setInterval(function(){if(!document.hidden)avisos(ctx).catch(function(){});},60000);}
    setInterval(function(){if(chaveVer()!==CHIPK){chip(ctx).catch(function(){});}},1200);}

  window.Gami={liberado:liberado,avHtml:avHtml,avMapa:avMapa,avUids:avUids,avUrl:avUrl,escolher:escolher,exigeAvatar:exigeAvatar,avatares:AVLIST,tela:tela,mini:mini,simGraf:simGraf,alvo:alvo,nomeTrofeu:nomeTrofeu,img:img,inicia:inicia,css:css,cats:CATS};
})();
