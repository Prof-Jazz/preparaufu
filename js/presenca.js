/* Presença: avisa ao site que o aluno está online (e se está estudando) */
(function(){
  function ping(){
    try{
      if(typeof SB==='undefined'||!SB)return;
      var s=null;try{s=JSON.parse(localStorage.getItem('bqufu-sessao')||'null');}catch(e){}
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session){try{Object.keys(sessionStorage).filter(function(x){return x.indexOf('bqufu-aviso-venc-')===0;}).forEach(function(x){sessionStorage.removeItem(x);});}catch(e){}return;}
        var est=!!(s&&s.rodando);
        SB.rpc('ping',{p_estudando:est,p_materia:s?s.materia:null,p_tipo:s?s.tipo:null,p_desde:s?new Date(s.inicio).toISOString():null}).then(function(){},function(){});
      });
    }catch(e){}
  }
  window.pingPresenca=ping;
  function navArea(){
    try{
      if(typeof SB==='undefined'||!SB||/^\/mentoria\//.test(location.pathname))return;
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;
        SB.rpc('minhas_areas').then(function(x){var a=x&&x.data;if(!a||!a.mentoria||a.papel==='admin')return;
          var navs=document.querySelectorAll('header nav');
          navs.forEach(function(nav){
            if(!a.turma){nav.querySelectorAll('a').forEach(function(l){var h=l.getAttribute('href')||'';if(/(^|[.\/])aulas\/|assessoria/.test(h))l.style.display='none';});}
            if(!nav.querySelector('a[href="/mentoria/"]')){var l=document.createElement('a');l.href='/mentoria/';l.textContent='Minha Assessoria';var c=nav.querySelector('a');if(c)l.className=c.className;var sair=nav.querySelector('#sair,button:last-child');if(sair&&sair.parentNode===nav)nav.insertBefore(l,sair);else nav.appendChild(l);}
          });
        },function(){});
      });
    }catch(e){}
  }
  function ativo(fn,ms){if(document.prerendering)document.addEventListener('prerenderingchange',function(){setTimeout(fn,ms);},{once:true});else setTimeout(fn,ms);}
  ativo(navArea,1200);
  function logoAreas(){
    try{
      if(typeof SB==='undefined'||!SB)return;
      if(sessionStorage.getItem('bqufu-mentoria-puro'))return;
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;
        SB.rpc('minhas_areas').then(function(x){var a=x&&x.data;if(!a||!a.turma||!a.mentoria)return;
          document.querySelectorAll('a.logos').forEach(function(l){l.href='/?area=escolher';l.title='Escolher a área: Turmas ou Assessoria individual';});
        },function(){});
      });
    }catch(e){}
  }
  setTimeout(logoAreas,800);
  var AC=null;
  function somMsg(){try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();if(AC.state==='suspended')AC.resume();
    [[880,0],[1320,0.16]].forEach(function(n){var o=AC.createOscillator(),g=AC.createGain();o.type='sine';o.frequency.value=n[0];
      var t=AC.currentTime+n[1];g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(0.25,t+0.02);g.gain.exponentialRampToValueAtTime(0.0001,t+0.22);o.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+0.25);});}catch(e){}}
  document.addEventListener('click',function(){try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();if(AC.state==='suspended')AC.resume();}catch(e){}},{once:true});
  function toastMsg(nome,n,uid){try{var t=document.getElementById('msgToast');if(!t){t=document.createElement('a');t.id='msgToast';
      t.style.cssText='position:fixed;right:18px;bottom:18px;z-index:200;display:flex;align-items:center;gap:12px;max-width:340px;padding:14px 16px;border-radius:16px;background:#16304F;color:#fff;text-decoration:none;font:600 14.5px system-ui,sans-serif;box-shadow:0 14px 40px rgba(0,0,0,.4);border:1px solid #DDDD24;transition:opacity .3s,transform .3s';
      document.body.appendChild(t);}
    t.href='/estudos/#mensagens'+(uid?'/'+uid+'/'+encodeURIComponent(nome||''):'');
    t.onclick=function(ev){t.style.opacity='0';t.style.transform='translateY(10px)';
      if(/^\/estudos\//.test(location.pathname)){ev.preventDefault();try{if(uid&&typeof abreChat==='function')abreChat(uid,nome||'');else if(typeof abreCaixa==='function')abreCaixa();}catch(e){}}};
    t.innerHTML='<span style="flex:none;width:38px;height:38px;border-radius:50%;background:#DDDD24;color:#16304F;display:grid;place-items:center;font-size:18px">&#9993;</span><span><b style="display:block;font-size:15px">Nova mensagem'+(n>1?'s':'')+'</b><span style="opacity:.85">'+(nome?('de '+nome.replace(/[<>&]/g,'')):'')+(n>1?' · '+n+' não lidas':'')+'</span></span>';
    t.style.opacity='1';t.style.transform='none';clearTimeout(t._tm);t._tm=setTimeout(function(){t.style.opacity='0';t.style.transform='translateY(10px)';},9000);}catch(e){}}
  function avisoMsgs(){
    try{
      if(typeof SB==='undefined'||!SB)return;
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;
        SB.rpc('nao_lidas').then(function(x){var n=x&&x.data||0;
          var antes=null;try{antes=sessionStorage.getItem('bqufu-nl');}catch(e){}
          try{sessionStorage.setItem('bqufu-nl',String(n));}catch(e){}
          if(antes===null&&n>0){SB.rpc('minhas_conversas').then(function(c){var L=(c&&c.data)||[];var u=L.find(function(z){return z.nao_lidas>0;});toastMsg(u?u.nome:'',n,u?u.uid:null);},function(){});}
          if(antes!==null&&n>+antes){somMsg();
            SB.rpc('minhas_conversas').then(function(c){var L=(c&&c.data)||[];var u=L.find(function(z){return z.nao_lidas>0;});toastMsg(u?u.nome:'',n,u?u.uid:null);},function(){toastMsg('',n);});}
          /* só no link da Sala de Estudos (antes pegava todo link para /estudos/: Caderno de Erros, Simulados, Dashboard...) */
          document.querySelectorAll('header nav a[href$="estudos/#sala"],header nav a[href$="estudos/"]').forEach(function(l){var b=l.querySelector('.msgbdg');
            if(!n){if(b)b.remove();return;}
            if(!b){b=document.createElement('em');b.className='msgbdg';b.style.cssText='display:inline-grid;place-items:center;min-width:18px;height:18px;padding:0 5px;margin-left:6px;border-radius:999px;background:#E5484D;color:#fff;font:800 11px system-ui;font-style:normal;vertical-align:middle';l.appendChild(b);}
            b.textContent=n;b.title=n+' mensagem(ns) nova(s) na Sala de Estudos';});
        },function(){});
      });
    }catch(e){}
  }
  function toastVA(tit,sub,href){try{var t=document.getElementById('vaToast');if(!t){t=document.createElement('a');t.id='vaToast';
      t.style.cssText='position:fixed;right:18px;bottom:96px;z-index:200;display:flex;align-items:center;gap:12px;max-width:360px;padding:14px 16px;border-radius:16px;background:#16304F;color:#fff;text-decoration:none;font:600 14.5px system-ui,sans-serif;box-shadow:0 14px 40px rgba(0,0,0,.4);border:1px solid #DDDD24;transition:opacity .3s,transform .3s;opacity:0;transform:translateY(10px)';
      document.body.appendChild(t);}
    t.href=href;var e=function(x){return String(x||'').replace(/[<>&"]/g,'');};
    t.innerHTML='<span style="flex:none;width:38px;height:38px;border-radius:50%;background:#DDDD24;color:#16304F;display:grid;place-items:center;font:800 19px system-ui">?</span><span><b style="display:block;font-size:15px">'+e(tit)+'</b><span style="opacity:.85">'+e(sub)+'</span></span>';
    t.style.opacity='1';t.style.transform='none';clearTimeout(t._tm);t._tm=setTimeout(function(){t.style.opacity='0';t.style.transform='translateY(10px)';},10000);}catch(x){}}
  function avisoVA(){
    try{
      if(typeof SB==='undefined'||!SB)return;
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;
        SB.rpc('va_alertas').then(function(x){var a=x&&x.data;if(!a)return;var n=a.n||0,u=a.ultima;
          var antes=null;try{antes=sessionStorage.getItem('bqufu-va-n');sessionStorage.setItem('bqufu-va-n',String(n));}catch(e){}
          var prof=a.papel==='prof';
          var mostra=function(){if(!u)return;
            if(prof)toastVA(n>1?n+' dúvidas novas em Minhas Aulas':'Nova dúvida em Minhas Aulas',(u.nome?u.nome+' · ':'')+(u.titulo||''),'/minhasaulas/#duvidas');
            else toastVA('O Prof. Jazz respondeu sua dúvida',u.titulo||'','/minhasaulas/#a/'+u.aula);};
          var aqui=/^\/minhasaulas\//.test(location.pathname)&&(prof?location.hash==='#duvidas':(u&&location.hash==='#a/'+u.aula));
          if(!aqui){if(antes===null&&n>0)mostra();else if(antes!==null&&n>+antes){somMsg();mostra();}}
          document.querySelectorAll('header nav a[href*="minhasaulas/"]').forEach(function(l){var b=l.querySelector('.vabdg');
            if(!n){if(b)b.remove();return;}
            if(!b){b=document.createElement('em');b.className='vabdg';b.style.cssText='display:inline-grid;place-items:center;min-width:18px;height:18px;padding:0 5px;margin-left:6px;border-radius:999px;background:#E5484D;color:#fff;font:800 11px system-ui;font-style:normal;vertical-align:middle';l.appendChild(b);}
            b.textContent=n;b.title=prof?n+' dúvida(s) nova(s) nas videoaulas':n+' resposta(s) nova(s) do Prof. Jazz';});
        },function(){});
      });
    }catch(e){}
  }
  window.avisoVA=avisoVA;
  ativo(avisoVA,2200);setInterval(function(){if(!document.hidden)avisoVA();},30000);
  function avisoErros(){try{if(typeof SB==='undefined'||!SB)return;SB.auth.getSession().then(function(r){if(!r||!r.data||!r.data.session)return;
    SB.rpc('banco_erros_alertas').then(function(x){var a=x&&x.data;if(!a)return;var n=a.n||0,u=a.ultima,prof=a.papel==='prof';
      var antes=null;try{antes=sessionStorage.getItem('bqufu-be-n');sessionStorage.setItem('bqufu-be-n',String(n));}catch(e){}
      var aqui=/^\/bancodequestoes\//.test(location.pathname)&&(prof?location.hash==='#erros':true);
      var mostra=function(){if(!u)return;if(prof)toastVA(n>1?n+' avisos de erro no Banco de Questões':'Aviso de erro no Banco de Questões',(u.nome?u.nome+' · ':'')+'questão '+(u.questao||''),'/bancodequestoes/#erros');
        else toastVA(u.status==='corrigido'?'O Prof. Jazz corrigiu a questão que você avisou':'O Prof. Jazz conferiu o seu aviso de erro','questão '+(u.questao||''),'/bancodequestoes/');};
      if(!aqui&&n>0&&(antes===null||n>+antes)){if(antes!==null)somMsg();mostra();}},function(){});});}catch(x){}}
  ativo(avisoErros,3500);setInterval(function(){if(!document.hidden)avisoErros();},60000);
  window.avisoMsgs=avisoMsgs;
  ativo(avisoMsgs,1500);setInterval(function(){if(!document.hidden)avisoMsgs();},20000);
  /* Atendimentos: aviso ao aluno de assessoria marcada, remarcada ou cancelada pela equipe (fica até ele confirmar) */
  function avisoAtend(){
    try{
      if(typeof SB==='undefined'||!SB||/^\/atendimentos\//.test(location.pathname))return;
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;
        SB.rpc('atend_alertas').then(function(x){var L=(x&&x.data)||[];var box=document.getElementById('atToast');
          if(!L.length){if(box)box.remove();return;}
          SB.rpc('minhas_areas').then(function(y){var ar=(y&&y.data)||{};var href=ar.mentoria&&!ar.turma?'/mentoria/#encontros':'/aulas/#agenda';
            var e=function(z){return String(z||'').replace(/[<>&"]/g,'');};
            var DS=['domingo','segunda','terça','quarta','quinta','sexta','sábado'],h=function(d){return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');};
            var linhas=L.map(function(a){var d=new Date(a.inicio),f=new Date(a.fim);
              return '<div style="padding:8px 0;border-top:1px solid rgba(255,255,255,.15)"><b style="display:block;font-size:15px;color:'+(a.cancelado?'#FF8A8F':'#DDDD24')+'">'+(a.cancelado?'Assessoria cancelada':'Assessoria agendada para você')+'</b>'+
                '<span>'+DS[d.getDay()]+', '+String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0')+', das '+h(d)+' às '+h(f)+' · com '+e(a.resp_nome)+'</span></div>';}).join('');
            if(!box){box=document.createElement('div');box.id='atToast';
              box.style.cssText='position:fixed;left:18px;bottom:18px;z-index:210;max-width:380px;padding:14px 16px;border-radius:16px;background:#16304F;color:#fff;font:500 14px system-ui,sans-serif;box-shadow:0 14px 40px rgba(0,0,0,.45);border:2px solid #DDDD24';
              document.body.appendChild(box);}
            var ids=L.map(function(a){return a.id;});
            box.innerHTML='<div style="display:flex;align-items:center;gap:10px;margin-bottom:4px"><span style="flex:none;width:34px;height:34px;border-radius:50%;background:#DDDD24;color:#16304F;display:grid;place-items:center;"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#16304F" stroke-width="2.2" stroke-linecap="round"><rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/></svg></span><b style="font-size:16px">'+(L.length>1?L.length+' avisos de assessoria':'Aviso de assessoria')+'</b></div>'+linhas+
              '<div style="display:flex;gap:8px;margin-top:10px"><a id="atVer" href="'+href+'" style="flex:1;text-align:center;background:#DDDD24;color:#16304F;border-radius:10px;padding:9px 10px;font-weight:700;text-decoration:none">Ver na agenda</a><button id="atOk" style="flex:1;background:transparent;color:#fff;border:1px solid rgba(255,255,255,.5);border-radius:10px;padding:9px 10px;font-weight:700;cursor:pointer">Ok, vi</button></div>';
            var marca=function(){SB.rpc('atend_visto',{p_ids:ids}).then(function(){},function(){});box.remove();};
            box.querySelector('#atOk').onclick=marca;box.querySelector('#atVer').onclick=function(){marca();};
          },function(){});
        },function(){});
      });
    }catch(e){}
  }
  window.avisoAtend=avisoAtend;
  ativo(avisoAtend,2800);setInterval(function(){if(!document.hidden)avisoAtend();},120000);
  /* Lembrete do dia: na primeira vez que o aluno entra no dia do atendimento, um aviso no meio da tela
     ("Hoje você tem atendimento com ... às ..."). Uma vez por atendimento por dia (localStorage). Vale para
     atendimentos (turmas e assessoria) e para encontros da assessoria individual marcados direto (m_encontros sem atend).
     No "Ver como aluno" mostra o do aluno visto (uma vez por sessão). Equipe, fora do Ver como aluno, não recebe. */
  function lembreteHoje(){
    try{
      if(typeof SB==='undefined'||!SB||/^\/atendimentos\//.test(location.pathname)||document.getElementById('lbHoje'))return;
      var g=function(k){try{return sessionStorage.getItem(k);}catch(e){return null;}};
      var ver=null;try{var v=JSON.parse(g('bqufu-ver')||'null'),mv=JSON.parse(g('bqufu-mentoria-ver')||'null');
        if(g('bqufu-exemplo')&&v&&v.email)ver=v.email;else if(g('bqufu-mentoria-puro')&&mv&&mv.email)ver=mv.email;}catch(e){}
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;
        var eu=(r.data.session.user.email||'').toLowerCase();
        SB.rpc('is_staff').then(function(st){
          if(st&&st.data&&!ver)return;
          var alvo=ver||eu,hoje=new Date(),z=function(n){return String(n).padStart(2,'0');},
              dia=hoje.getFullYear()+'-'+z(hoje.getMonth()+1)+'-'+z(hoje.getDate()),
              chave=(ver?'bqufu-lb-ver-':'bqufu-lb-')+alvo+'-'+dia,arm=ver?sessionStorage:localStorage,vistos=[];
          try{vistos=JSON.parse(arm.getItem(chave)||'[]');}catch(e){}
          /* limpa lembretes de dias anteriores */
          try{if(!ver)Object.keys(localStorage).forEach(function(k){if(k.indexOf('bqufu-lb-')===0&&k.slice(-10)!==dia)localStorage.removeItem(k);});}catch(e){}
          var pa=SB.rpc('meus_atendimentos',ver?{p_email:ver}:{}).then(function(x){return (x&&x.data)||[];},function(){return [];});
          var pe=SB.from('m_encontros').select('id,data,ini,fim,titulo,link,atend').eq('email',alvo).eq('data',dia).then(function(x){return (x&&x.data)||[];},function(){return [];});
          Promise.all([pa,pe]).then(function(R){
            var agora=Date.now(),L=[];
            R[0].forEach(function(a){if(a.cancelado)return;var i=new Date(a.inicio),f=new Date(a.fim);
              if(i.getFullYear()===hoje.getFullYear()&&i.getMonth()===hoje.getMonth()&&i.getDate()===hoje.getDate()&&f.getTime()>agora)
                L.push({k:'a'+a.id,i:i,f:f,com:a.resp_nome||'a equipe',link:a.link||''});});
            R[1].forEach(function(e){if(e.atend||!e.ini)return;var i=new Date(dia+'T'+String(e.ini).slice(0,5)+':00'),f=e.fim?new Date(dia+'T'+String(e.fim).slice(0,5)+':00'):new Date(i.getTime()+3600e3);
              if(f.getTime()>agora)L.push({k:'e'+e.id,i:i,f:f,com:'o Prof. Jazz',link:e.link||'',tit:e.titulo||''});});
            L=L.filter(function(x){return vistos.indexOf(x.k)<0;}).sort(function(a,b){return a.i-b.i;});
            if(!L.length||document.getElementById('lbHoje'))return;
            var h=function(d){return z(d.getHours())+':'+z(d.getMinutes());},e=function(t){return String(t||'').replace(/[<>&"]/g,'');};
            var cx=document.createElement('div');cx.id='lbHoje';cx.setAttribute('role','dialog');cx.setAttribute('aria-modal','true');cx.setAttribute('aria-labelledby','lbT');
            cx.style.cssText='position:fixed;inset:0;z-index:230;background:rgba(5,8,18,.55);display:flex;align-items:center;justify-content:center;padding:18px';
            var linhas=L.map(function(x){var ja=x.i.getTime()<=agora;
              return '<div style="padding:12px 0;border-top:1px solid rgba(255,255,255,.16)"><div style="font-size:17px;line-height:1.35"><b style="color:#DDDD24">'+(ja?'Agora, até '+h(x.f):'Hoje, às '+h(x.i))+'</b>'+(ja?'':' <span style="opacity:.8">(até '+h(x.f)+')</span>')+'</div>'+
                '<div style="margin-top:3px;font-size:15px">Atendimento com <b>'+e(x.com)+'</b>'+(x.tit?' · '+e(x.tit):'')+'</div>'+
                (x.link?'<a href="'+e(x.link)+'" target="_blank" rel="noopener" style="display:inline-block;margin-top:9px;background:#DDDD24;color:#16304F;border-radius:10px;padding:8px 14px;font-weight:800;text-decoration:none">Entrar no atendimento</a>':'')+'</div>';}).join('');
            var algum=L.some(function(x){return x.i.getTime()<=agora;});
            cx.innerHTML='<div style="max-width:420px;width:100%;background:#16304F;color:#fff;border:2px solid #DDDD24;border-radius:18px;box-shadow:0 20px 60px rgba(0,0,0,.5);padding:18px 20px;font:500 15px system-ui,sans-serif">'+
              '<div style="display:flex;align-items:center;gap:12px;margin-bottom:8px"><span style="flex:none;width:42px;height:42px;border-radius:50%;background:#DDDD24;display:grid;place-items:center"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#16304F" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/><path d="M12 13v3l2 1"/></svg></span>'+
              '<div><div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;opacity:.75">Lembrete</div><b id="lbT" style="font-size:19px">'+(algum&&L.length===1?'Seu atendimento é agora':L.length>1?'Hoje você tem '+L.length+' atendimentos':'Hoje você tem atendimento')+'</b></div></div>'+linhas+
              '<p style="margin:10px 0 0;font-size:13px;opacity:.75">Chegue alguns minutos antes, com suas dúvidas anotadas.</p>'+
              '<button type="button" id="lbOk" style="margin-top:14px;width:100%;background:transparent;color:#fff;border:1px solid rgba(255,255,255,.55);border-radius:10px;padding:10px;font-weight:700;font-size:15px;cursor:pointer">Ok, entendi</button></div>';
            document.body.appendChild(cx);
            var fecha=function(){try{arm.setItem(chave,JSON.stringify(vistos.concat(L.map(function(x){return x.k;}))));}catch(e){}cx.remove();document.removeEventListener('keydown',esc);};
            var esc=function(ev){if(ev.key==='Escape')fecha();};document.addEventListener('keydown',esc);
            cx.addEventListener('mousedown',function(ev){if(ev.target===cx)fecha();});
            cx.querySelector('#lbOk').onclick=fecha;cx.querySelectorAll('a').forEach(function(a){a.addEventListener('click',fecha);});
            cx.querySelector('#lbOk').focus();
          });
        },function(){});
      });
    }catch(e){}
  }
  window.lembreteHoje=lembreteHoje;
  /* Barra de novidade no rodapé, usada pelos avisos de material e de aula nova. o: {icone,txt,dest,visto(),fechou()} */
  function barraNovo(o){
    var d=document.createElement('div');d.id='matNovo';d.setAttribute('role','status');
    d.style.cssText='position:fixed;left:0;right:0;margin:0 auto;width:fit-content;box-sizing:border-box;bottom:16px;z-index:2147482990;display:flex;align-items:center;gap:10px;background:#16304F;color:#fff;border:1px solid rgba(242,200,17,.55);border-left:5px solid #F2C811;border-radius:12px;padding:10px 10px 10px 12px;box-shadow:0 8px 24px rgba(0,0,0,.35);font:500 14px/1.35 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;max-width:min(620px,calc(100vw - 32px));animation:matSobe .35s ease';
    d.innerHTML='<style>@keyframes matSobe{from{opacity:0;transform:translateY(12px)}}</style><img src="'+o.icone+'" alt="" aria-hidden="true" style="width:30px;height:30px;flex:none"><button type="button" data-a style="background:none;border:0;color:#fff;font:inherit;cursor:pointer;text-align:left;padding:0">'+o.txt+' <u style="color:#F2C811;font-weight:700;white-space:nowrap">Ver agora</u></button><button type="button" data-x aria-label="Fechar" title="Fechar" style="background:rgba(255,255,255,.14);border:0;color:#fff;width:28px;height:28px;border-radius:50%;cursor:pointer;font:700 16px/1 system-ui,sans-serif;flex:none">×</button>';
    var visto=function(){o.visto();d.remove();};
    d.querySelector('[data-a]').onclick=function(){visto();if(location.pathname===o.dest.split('#')[0]){location.hash=o.dest.split('#')[1]||'';location.reload();}else location.href=o.dest;};
    d.querySelector('[data-x]').onclick=function(){visto();if(o.fechou)o.fechou();};
    /* se a barra de atualização da plataforma estiver aberta, fica logo acima dela */
    var up=[].slice.call(document.body.children).filter(function(x){return x!==d&&/Saiu uma atualização/.test(x.textContent||'');})[0];if(up)d.style.bottom=(16+up.offsetHeight+10)+'px';
    /* no celular, se o aviso de mensagem nova estiver no canto de baixo, fica acima dele */
    if(innerWidth<700){var mg=[].slice.call(document.body.children).filter(function(x){if(x===d||x===up)return false;var cs=getComputedStyle(x);return cs.position==='fixed'&&/Nova mensagem/.test(x.textContent||'')&&x.getBoundingClientRect().bottom>innerHeight-200;})[0];if(mg)d.style.bottom=(innerHeight-mg.getBoundingClientRect().top+10)+'px';}
    document.body.appendChild(d);
  }
  /* Aviso "aula nova no ar": videoaula publicada em Minhas Aulas (va_aulas.publicado_em) ou arquivo novo numa aula (va_pdfs.criado).
     A RLS só devolve o que a turma do aluno vê. Aula que ele já concluiu não entra. Visto = localStorage 'bqufu-aula-visto-<email>'.
     Na primeira vez olha os últimos 15 dias, nunca antes de 31/12/2026 (estreia do aviso). Equipe só vê no "Ver como aluno".
     Vem antes do aviso de material; o de material aparece quando este fecha ou não tem nada. Devolve true se mostrou. */
  function avisoAula(){
    var nada=function(){return false;};
    try{
      if(typeof SB==='undefined'||!SB||document.getElementById('matNovo'))return Promise.resolve(true);
      var ss=function(k){try{return sessionStorage.getItem(k);}catch(e){return null;}},ex=!!(ss('bqufu-exemplo')||ss('bqufu-va-aluno')||ss('bqufu-mentoria-puro'));
      return SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return false;var eu=(r.data.session.user.email||'').toLowerCase();
        return Promise.all([SB.rpc('is_staff'),SB.rpc('minhas_areas')]).then(function(P){
          var st=!!(P[0]&&P[0].data),A=(P[1]&&P[1].data)||{};if(st?!ex:!(A.turma||A.mentoria))return false;
          var arm=st?sessionStorage:localStorage,kv='bqufu-aula-visto-'+eu,desde=null;try{desde=arm.getItem(kv);}catch(e){}
          if(!desde){desde=new Date(Date.now()-15*864e5).toISOString();if(desde<'2026-12-31T03:00:00.000Z')desde='2026-12-31T03:00:00.000Z';}
          var ult=ss('bqufu-aula-ult')||'',d=function(x){return (x&&x.data)||[];};
          return Promise.all([SB.from('va_aulas').select('id,titulo,curso,publicado_em').gt('publicado_em',desde).order('publicado_em',{ascending:false}).limit(30),
            SB.from('va_pdfs').select('id,nome,aula,criado').gt('criado',desde).order('criado',{ascending:false}).limit(30),
            SB.from('va_feito').select('aula').eq('email',eu)]).then(function(R){
            var feito={},nova={},L=[],falta=[];if(!st)d(R[2]).forEach(function(f){feito[f.aula]=1;});
            d(R[0]).forEach(function(a){nova[a.id]=1;if(!feito[a.id]&&location.hash!=='#a/'+a.id)L.push({aula:a.id,curso:a.curso,nome:a.titulo,em:a.publicado_em});});
            d(R[1]).forEach(function(f){if(nova[f.aula]||location.hash==='#a/'+f.aula)return;L.push({aula:f.aula,nome:f.nome,em:f.criado,arq:true});falta.push(f.aula);});
            if(!L.length)return false;L.sort(function(a,b){return a.em<b.em?1:-1;});
            if(ult&&L[0].em<=ult)return false;   /* já mostrado nesta sessão e nada mais novo */
            return (falta.length?SB.from('va_aulas').select('id,titulo,curso').in('id',falta):Promise.resolve({data:[]})).then(function(x){
              var T={};d(x).forEach(function(a){T[a.id]=a;});L.forEach(function(i){if(i.arq&&T[i.aula]){i.curso=T[i.aula].curso;i.de=T[i.aula].titulo;}});
              return SB.from('va_cursos').select('id,titulo').in('id',[L[0].curso]).then(function(c){
                if(document.getElementById('matNovo'))return true;
                var e=function(t){return String(t||'').replace(/[<>&"]/g,'').replace(/\s+/g,' ').trim();},um=L[0],sec=(d(c)[0]||{}).titulo,mesma=L.every(function(i){return i.curso===um.curso;}),so=L.every(function(i){return !i.arq;});
                var txt=L.length===1?(um.arq?'Material novo na aula <b>'+e(um.de)+'</b>: <b>'+e(um.nome)+'</b>.':'Aula nova no ar: <b>'+e(um.nome)+'</b>'+(sec?' <span style="opacity:.8">(em '+e(sec)+')</span>':'')+'.')
                  :(so?'Acabamos de publicar '+L.length+' aulas novas: ':L.length+' novidades em Minhas Aulas: ')+'<b>'+e(L[0].nome)+'</b>'+(L.length>2?', ':' e ')+'<b>'+e(L[1].nome)+'</b>'+(L.length>2?' e mais '+(L.length-2):'')+'.';
                try{sessionStorage.setItem('bqufu-aula-ult',um.em);}catch(x){}
                barraNovo({icone:'/img/icones/video.webp',txt:txt,dest:'/minhasaulas/'+(L.length===1?'#a/'+um.aula:mesma&&um.curso?'#c/'+um.curso:'#'),
                  visto:function(){try{arm.setItem(kv,new Date().toISOString());}catch(x){}},fechou:function(){setTimeout(avisoMaterial,600);}});
                return true;});});
          });
        });
      }).then(null,nada);
    }catch(e){return Promise.resolve(false);}
  }
  window.avisoAula=avisoAula;
  function avisoNovo(){avisoAula().then(function(m){if(!m)avisoMaterial();});}
  /* Aviso "material novo no ar": barra discreta no rodapé (igual à de atualização da plataforma) quando o professor libera
     material para a turma do aluno (arquivos.liberado_em; RLS só devolve o que ele pode ver) ou põe na pasta da assessoria
     (m_arquivos.criado). Visto = localStorage 'bqufu-mat-visto-<email>' (ao clicar ou fechar). Na primeira vez olha os
     últimos 7 dias. Aparece no máximo uma vez por sessão para o mesmo material. Equipe não recebe. */
  function avisoMaterial(){
    try{
      if(typeof SB==='undefined'||!SB||document.getElementById('matNovo'))return;
      SB.auth.getSession().then(function(r){
        if(!r||!r.data||!r.data.session)return;var eu=(r.data.session.user.email||'').toLowerCase();
        SB.rpc('is_staff').then(function(st){if(st&&st.data)return;
          SB.rpc('minhas_areas').then(function(ar){var A=(ar&&ar.data)||{};if(!A.turma&&!A.mentoria)return;
            var kv='bqufu-mat-visto-'+eu,desde=null;try{desde=localStorage.getItem(kv);}catch(e){}
            if(!desde)desde=new Date(Date.now()-7*864e5).toISOString();
            var ult='';try{ult=sessionStorage.getItem('bqufu-mat-ult')||'';}catch(e){}
            var pt=A.turma?SB.from('arquivos').select('id,nome,pasta,liberado_em').gt('liberado_em',desde).order('liberado_em',{ascending:false}).limit(30).then(function(x){return (x&&x.data)||[];},function(){return [];}):Promise.resolve([]);
            var pm=A.mentoria?SB.from('m_arquivos').select('id,nome,pasta,criado').gt('criado',desde).order('criado',{ascending:false}).limit(30).then(function(x){return (x&&x.data)||[];},function(){return [];}):Promise.resolve([]);
            Promise.all([pt,pm]).then(function(R){
              var L=[],vis={};
              R[0].forEach(function(f){if(!f.pasta)return;var k=f.nome.toLowerCase();if(vis[k])return;vis[k]=1;L.push({nome:f.nome,pasta:f.pasta,em:f.liberado_em,ment:false});});
              R[1].forEach(function(f){var k=f.nome.toLowerCase();if(vis[k])return;vis[k]=1;L.push({nome:f.nome,pasta:f.pasta,em:f.criado,ment:true});});
              if(!L.length)return;L.sort(function(a,b){return a.em<b.em?1:-1;});
              if(ult&&L[0].em<=ult)return;   /* já mostrado nesta sessão e nada mais novo */
              var tabs=[L[0].ment?'m_pastas':'pastas',[L[0].pasta]];
              SB.from(tabs[0]).select('id,nome').in('id',tabs[1]).then(function(pp){var PN={};((pp&&pp.data)||[]).forEach(function(p){PN[p.id]=p.nome;});
                if(document.getElementById('matNovo'))return;
                var e=function(t){return String(t||'').replace(/[<>&"]/g,'');},sem=function(n){return n.replace(/\.[A-Za-z0-9]{1,6}$/,'');};
                var um=L[0],mesma=L.every(function(x){return x.pasta===um.pasta&&x.ment===um.ment;});
                var txt=L.length===1?'Material novo no ar: <b>'+e(sem(um.nome))+'</b>'+(PN[um.pasta]?' <span style="opacity:.8">(pasta '+e(PN[um.pasta])+')</span>':'')+'.'
                  :'Acabamos de liberar '+L.length+' materiais novos: <b>'+e(sem(L[0].nome))+'</b>, <b>'+e(sem(L[1].nome))+'</b>'+(L.length>2?' e mais '+(L.length-2):'')+'.';
                var base=um.ment?'/mentoria/#materiais':'/aulas/#materiais',dest=mesma&&um.pasta?base+'/'+um.pasta:base;
                try{sessionStorage.setItem('bqufu-mat-ult',L[0].em);}catch(x){}
                barraNovo({icone:'/img/icones/pasta.webp',txt:txt,dest:dest,visto:function(){try{localStorage.setItem(kv,new Date().toISOString());}catch(x){}}});});
            });
          },function(){});
        },function(){});
      });
    }catch(e){}
  }
  window.avisoMaterial=avisoMaterial;
  ativo(avisoNovo,3000);setInterval(function(){if(!document.hidden)avisoNovo();},600000);
  ativo(lembreteHoje,2000);setInterval(function(){if(!document.hidden)lembreteHoje();},300000);
  function modoAlunoMentoria(){
    try{
      if(/^\/mentoria\//.test(location.pathname))return;
      var pu=sessionStorage.getItem('bqufu-mentoria-puro'),v=JSON.parse(sessionStorage.getItem('bqufu-mentoria-ver')||'null');
      if(!pu||!v||!v.email)return;
      document.querySelectorAll('header nav').forEach(function(nav){
        nav.querySelectorAll('a').forEach(function(l){var h=l.getAttribute('href')||'';if(/(^|[.\/])aulas\/|assessoria|area=escolher/.test(h))l.style.display='none';});
        var c=nav.querySelector('a');var sair=nav.querySelector('#sair,button:last-child');
        var m=document.createElement('a');m.href='/mentoria/';m.textContent='Minha Assessoria';if(c)m.className=c.className;
        var b=document.createElement('a');b.href='/mentoria/';b.textContent='Sair do modo aluno';if(c)b.className=c.className;b.style.borderColor='#DDDD24';b.style.color='#DDDD24';
        b.onclick=function(){try{sessionStorage.removeItem('bqufu-mentoria-puro');}catch(e){}};
        if(sair&&sair.parentNode===nav){nav.insertBefore(m,sair);nav.insertBefore(b,sair);}else{nav.appendChild(m);nav.appendChild(b);}
      });
    }catch(e){}
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',modoAlunoMentoria);else modoAlunoMentoria();
  ativo(ping,2500);
  setInterval(function(){if(!document.hidden)ping();},60000);
  document.addEventListener('visibilitychange',function(){if(!document.hidden)ping();});
})();
